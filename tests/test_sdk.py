"""Exercise the package with local, synthetic data and an in-memory transport."""

import hashlib
import json
import re
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from studio_sdk import StudioClient, StudioError
from studio_sdk.install import SKILLS, install
from studio_sdk.models import CreateRevisionRequest

ROOT = Path(__file__).resolve().parents[1]


def test_sdk_contract():
    spec = json.loads((ROOT / "openapi.json").read_text())
    paths = spec["paths"]
    assert "/api/v1/projects" in paths
    generated = set()
    for path, methods in paths.items():
        assert not any(
            segment in path
            for segment in (
                "/admin/",
                "/auth/",
                "/claim",
                "/heartbeat",
                "/private-workers",
                "/private-attempts",
                "/registration",
                "/generation-accounts",
                "/tokens",
            )
        )
        for operation in methods.values():
            if tool := operation.get("x-mcp"):
                assert hasattr(StudioClient, tool["name"])
                generated.add("studio_" + tool["name"])
    for name in re.findall(
        r'"\$ref": "#/components/schemas/([^"]+)"', json.dumps(spec)
    ):
        assert name in spec["components"]["schemas"]
    # The server exposes a separate binary upload adapter through MCP.
    for skill in SKILLS.glob("*/SKILL.md"):
        assert set(re.findall(r"\bstudio_\w+", skill.read_text())) <= generated | {
            "studio_upload_media"
        }


def test_install_preserves_customization(tmp_path):
    names = install(tmp_path)
    assert {"studio", "studio-assets", "studio-review", "studio-release"} <= set(names)
    assert install(tmp_path) == names
    path = tmp_path / ".agents/skills/studio/SKILL.md"
    path.write_text("local notes")
    with pytest.raises(ValueError, match="existing skill"):
        install(tmp_path)
    assert path.read_text() == "local notes"


def test_credential_scope_and_retry():
    calls = []

    def handle(request):
        assert request.url.host == "studio.example.org"
        assert request.headers["authorization"] == "Bearer example"
        calls.append(request.method)
        if len(calls) == 2:
            return httpx.Response(200, json={"items": []})
        return httpx.Response(503, json={"detail": "try later"})

    with StudioClient(
        "https://studio.example.org",
        "example",
        transport=httpx.MockTransport(handle),
        sleep=lambda _: None,
    ) as client:
        assert client.list_projects() == {"items": []}
        with pytest.raises(ValidationError):
            client.create_project({"title": "Test", "typo": True})
        with pytest.raises(StudioError, match="try later"):
            client.create_project({"title": "Test"})
    assert calls == ["GET", "GET", "POST"]


def test_resumable_upload(tmp_path):
    file = tmp_path / "example.txt"
    file.write_bytes(b"abcdefgh")
    sent = bytearray()
    parts = []

    def handle(request):
        if request.method == "POST":
            return httpx.Response(
                201,
                json={
                    "id": "up",
                    "part_bytes": 4,
                    "max_bytes": 100,
                    "expires_at": "2030-01-01T00:00:00Z",
                    "upload_path": "/api/v1/media/uploads/test",
                    "upload_url": "https://studio.example.org/api/v1/media/uploads/test",
                },
            )
        parts.append(request.headers["content-range"])
        if len(parts) == 1:
            sent.extend(request.content[:2])
            raise httpx.ReadError("interrupted")
        sent.extend(request.content)
        if len(sent) < 8:
            return httpx.Response(200, json={"received": len(sent)})
        return httpx.Response(
            201,
            json={
                "id": "done",
                "filename": file.name,
                "media_role": "document",
                "size_bytes": 8,
                "content_type": "text/plain",
                "created_at": "2026-01-01T00:00:00Z",
                "url": "/media/example",
                "sha256": hashlib.sha256(sent).hexdigest(),
            },
        )

    with StudioClient(
        "https://studio.example.org",
        "example",
        transport=httpx.MockTransport(handle),
        sleep=lambda _: None,
    ) as client:
        result = client.upload_file(file, media_role="document", reuse=False)
    assert parts == ["bytes 0-3/8", "bytes */8", "bytes 2-5/8", "bytes 6-7/8"]
    assert result.media.id == "done" and bytes(sent) == file.read_bytes()


def test_submit_only_uploads_explicit_inputs(monkeypatch, tmp_path):
    import argparse

    from studio_sdk import commands
    from studio_sdk.cli import submit

    parser = argparse.ArgumentParser()
    p, _ = commands.add_parsers(parser.add_subparsers(dest="cmd"))
    p.add_argument("--recipe", type=Path)
    recipe = tmp_path / "example.json"
    recipe.write_text(json.dumps({"source": "unrelated-file.txt"}))
    args = parser.parse_args(
        [
            "submit",
            "--project",
            "demo",
            "--stage",
            "script",
            "--label",
            "Example",
            "--media-id",
            "m1",
            "--recipe",
            str(recipe),
        ]
    )
    sent = []

    def capture(self, project, request):
        assert project == "demo"
        sent.append(request)
        raise StudioError("POST", "/example", 409, "stop after validation")

    monkeypatch.setattr(StudioClient, "create_revision", capture)
    with StudioClient(
        "https://studio.example.org",
        "example",
        transport=httpx.MockTransport(lambda _: pytest.fail("unexpected upload")),
    ) as client:
        for _ in range(2):
            with pytest.raises(StudioError):
                submit(args, client)
    assert isinstance(sent[0], CreateRevisionRequest)
    assert (
        sent[0].idempotency_key and sent[0].idempotency_key == sent[1].idempotency_key
    )
    assert sent[0].files == [] and sent[0].media_id == "m1"


def test_private_compute_and_restrictions():
    def response(request):
        if request.url.path == "/api/v1/me":
            return httpx.Response(
                200,
                json={
                    "user": {"name": "Agent"},
                    "workspace_id": "demo",
                    "role": "writer",
                    "capabilities": ["read", "produce"],
                    "restricted": True,
                },
            )
        if request.url.path == "/api/v1/compute":
            return httpx.Response(
                200, json={"preference": "own", "machines": [], "jobs": []}
            )
        assert request.url.path == "/api/v1/compute/jobs"
        assert request.method == "POST" and json.loads(request.content) == {
            "kind": "transcode",
            "media_id": "demo",
        }
        return httpx.Response(200, json={"id": "test", "state": "queued"})

    with StudioClient(
        "https://studio.example.org", "example", transport=httpx.MockTransport(response)
    ) as client:
        assert client.identity().restricted
        assert client.read_compute()["preference"] == "own"
        assert (
            client.queue_compute_job({"kind": "transcode", "media_id": "demo"})["id"]
            == "test"
        )


def test_private_batch_returns_a_job_per_frame():
    def response(request):
        assert request.url.path == "/api/v1/compute/jobs"
        body = json.loads(request.content)
        assert body["kind"] == "blender" and body["media_id"] == "scene"
        assert (body["frame"], body["end_frame"]) == (12, 15)
        return httpx.Response(
            200,
            json={
                "id": "first",
                "state": "queued",
                "job_ids": ["first", "second", "third", "last"],
            },
        )

    with StudioClient(
        "https://studio.example.org", "example", transport=httpx.MockTransport(response)
    ) as client:
        result = client.queue_compute_job(
            {"kind": "blender", "media_id": "scene", "frame": 12, "end_frame": 15}
        )
    assert result["job_ids"][0] == result["id"]
    assert dict(zip(range(12, 16), result["job_ids"], strict=True))[15] == "last"
