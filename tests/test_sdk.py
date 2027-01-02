"""Exercise the package with local, synthetic data and an in-memory transport."""

import hashlib
import json
import re
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from scenes_sdk import ScenesClient, ScenesError, cli
from scenes_sdk.install import SKILLS, install
from scenes_sdk.models import CreateRevisionRequest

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
                assert hasattr(ScenesClient, tool["name"])
                generated.add("scenes_" + tool["name"])
    for name in re.findall(
        r'"\$ref": "#/components/schemas/([^"]+)"', json.dumps(spec)
    ):
        assert name in spec["components"]["schemas"]
    # The server exposes a separate binary upload adapter through MCP.
    for skill in SKILLS.glob("*/SKILL.md"):
        assert set(re.findall(r"\bscenes_\w+", skill.read_text())) <= generated | {
            "scenes_upload_media"
        }


def test_install_preserves_customization(tmp_path):
    first = install(tmp_path)
    assert {"scenes", "scenes-feedback", "scenes-review"} <= set(first.skills)
    assert install(tmp_path) == first
    path = tmp_path / ".agents/skills/scenes/SKILL.md"
    path.write_text("local notes")
    assert install(tmp_path).kept == ["scenes"]
    assert path.read_text() == "local notes"


def test_credential_scope_and_retry():
    calls = []

    def handle(request):
        assert request.url.host == "scenes.example.org"
        assert request.headers["authorization"] == "Bearer example"
        calls.append(request.method)
        if len(calls) == 2:
            return httpx.Response(200, json={"items": []})
        return httpx.Response(503, json={"detail": "try later"})

    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=httpx.MockTransport(handle),
        sleep=lambda _: None,
    ) as client:
        assert client.list_projects() == {"items": []}
        with pytest.raises(ValidationError):
            client.create_project({"title": "Test", "typo": True})
        with pytest.raises(ScenesError, match="try later"):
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
                    "upload_url": "https://scenes.example.org/api/v1/media/uploads/test",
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

    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=httpx.MockTransport(handle),
        sleep=lambda _: None,
    ) as client:
        result = client.upload_file(file, media_role="document", reuse=False)
    assert parts == ["bytes 0-3/8", "bytes */8", "bytes 2-5/8", "bytes 6-7/8"]
    assert result.media.id == "done" and bytes(sent) == file.read_bytes()


def test_submit_only_uploads_explicit_inputs(monkeypatch, tmp_path):
    import argparse

    from scenes_sdk import commands
    from scenes_sdk.cli import submit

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
        raise ScenesError("POST", "/example", 409, "stop after validation")

    monkeypatch.setattr(ScenesClient, "create_revision", capture)
    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=httpx.MockTransport(lambda _: pytest.fail("unexpected upload")),
    ) as client:
        for _ in range(2):
            with pytest.raises(ScenesError):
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

    with ScenesClient(
        "https://scenes.example.org", "example", transport=httpx.MockTransport(response)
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

    with ScenesClient(
        "https://scenes.example.org", "example", transport=httpx.MockTransport(response)
    ) as client:
        result = client.queue_compute_job(
            {"kind": "blender", "media_id": "scene", "frame": 12, "end_frame": 15}
        )
    assert result["job_ids"][0] == result["id"]
    assert dict(zip(range(12, 16), result["job_ids"], strict=True))[15] == "last"


@pytest.mark.parametrize(
    ("name", "frames", "role", "job"),
    [
        ("a.blend", None, "general", {"kind": "blender", "frame": 1, "end_frame": 1}),
        (
            "a.blend",
            "12-111",
            "general",
            {"kind": "blender", "frame": 12, "end_frame": 111},
        ),
        ("a.mov", None, "video", {"kind": "transcode"}),
    ],
)
def test_compute_submit(monkeypatch, tmp_path, capsys, name, frames, role, job):
    path = tmp_path / name
    path.write_bytes(b"example")
    sent = []

    def response(request):
        if request.url.path == "/api/v1/compute":
            return httpx.Response(200, json={"preference": "hybrid"})
        sent.append(json.loads(request.content))
        return httpx.Response(200, json={"id": "j1", "job_ids": ["j1"]})

    def upload(self, file, *, media_role):
        assert (file, media_role) == (path, role)
        return "m1"

    client = ScenesClient(
        "https://scenes.example.org", "example", transport=httpx.MockTransport(response)
    )
    monkeypatch.setattr(ScenesClient, "from_env", lambda: client)
    monkeypatch.setattr(ScenesClient, "upload_media_id", upload)
    options = ["--frames", frames] if frames else []
    assert cli.run(["compute", "submit", str(path), *options]) == 0
    assert sent == [{**job, "media_id": "m1"}]
    assert json.loads(capsys.readouterr().out)["job_ids"] == ["j1"]


@pytest.mark.parametrize(
    ("name", "frames", "preference"),
    [
        ("a.blend", "1-101", "hybrid"),
        ("a.blend", "5-4", "hybrid"),
        ("a.blend", "0", "hybrid"),
        ("a.blend", "x", "hybrid"),
        ("a.mov", "1", "hybrid"),
        ("a.html", None, "hybrid"),
        ("a.blend", None, "cloud"),
    ],
)
def test_compute_submit_refuses_before_upload(tmp_path, name, frames, preference):
    path = tmp_path / name
    path.write_bytes(b"example")

    def response(request):
        assert request.method == "GET" and request.url.path == "/api/v1/compute"
        return httpx.Response(200, json={"preference": preference})

    with (
        ScenesClient(
            "https://scenes.example.org",
            "example",
            transport=httpx.MockTransport(response),
        ) as client,
        pytest.raises(ValueError),
    ):
        cli.compute_submit(path, frames, client)


def test_compute_jobs_by_id(monkeypatch, capsys):
    def response(request):
        assert request.url.path == "/api/v1/compute"
        ids = request.url.params.get_list("job_id")
        return httpx.Response(200, json={"jobs": [{"id": key} for key in ids]})

    client = ScenesClient(
        "https://scenes.example.org", "example", transport=httpx.MockTransport(response)
    )
    monkeypatch.setattr(ScenesClient, "from_env", lambda: client)
    assert cli.run(["compute", "jobs", "j1", "j2"]) == 0
    assert json.loads(capsys.readouterr().out) == [{"id": "j1"}, {"id": "j2"}]


def _media_transport(
    filename: str, payload: bytes, frame: bytes
) -> httpx.MockTransport:
    sha = hashlib.sha256(payload).hexdigest()

    def handle(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/v1/media/m1":
            return httpx.Response(
                200,
                json={
                    "id": "m1",
                    "filename": filename,
                    "media_role": "video",
                    "size_bytes": len(payload),
                    "content_type": "video/mp4",
                    "created_at": "2030-01-01T00:00:00Z",
                    "url": "/media/m1",
                    "sha256": sha,
                },
            )
        if request.url.path == "/api/v1/media/m1/content":
            return httpx.Response(200, content=payload)
        if request.url.path == "/api/v1/media/m1/last-frame":
            return httpx.Response(200, content=frame)
        raise AssertionError(f"Unexpected path {request.url.path}")

    return httpx.MockTransport(handle)


@pytest.mark.parametrize(
    ("raw_filename", "expected_media", "expected_frame"),
    [
        (r"foo\..\bar.mp4", "bar.mp4", "bar-last.png"),
        (r"..\secret.txt", "secret.txt", "secret-last.png"),
        (r"C:\evil\clip.mp4", "clip.mp4", "clip-last.png"),
        (r"a/b\c\..\clip.mov", "clip.mov", "clip-last.png"),
        (r"\\server\share\shot.mp4", "shot.mp4", "shot-last.png"),
        (r"..\.mp4", ".mp4", "video-last.png"),
    ],
)
def test_download_normalizes_backslash_filenames(
    tmp_path, raw_filename, expected_media, expected_frame
):
    payload = b"video-bytes"
    frame = b"png-bytes"
    out_dir = tmp_path / "downloads"
    out_dir.mkdir()

    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=_media_transport(raw_filename, payload, frame),
    ) as client:
        media_path = client.download_media("m1", out_dir)
        frame_path = client.download_last_frame("m1", out_dir)

    assert media_path == out_dir / expected_media
    assert media_path.parent == out_dir
    assert media_path.read_bytes() == payload
    assert frame_path == out_dir / expected_frame
    assert frame_path.parent == out_dir
    assert frame_path.read_bytes() == frame


@pytest.mark.parametrize(
    "raw_filename",
    [
        "",
        ".",
        "..",
        "D:clip.mp4",
        r"folder\D:clip.mp4",
        r"foo\..",
        r"foo\.",
        "foo\\",
        "foo/",
        r"..\..",
    ],
)
def test_download_rejects_unsafe_filenames_for_directory_dest(tmp_path, raw_filename):
    payload = b"video-bytes"
    frame = b"png-bytes"
    out_dir = tmp_path / "downloads"
    out_dir.mkdir()

    def handle(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/api/v1/media/m1"
        return httpx.Response(
            200,
            json={
                "id": "m1",
                "filename": raw_filename,
                "media_role": "video",
                "size_bytes": len(payload),
                "content_type": "video/mp4",
                "created_at": "2030-01-01T00:00:00Z",
                "url": "/media/m1",
                "sha256": hashlib.sha256(payload).hexdigest(),
            },
        )

    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=httpx.MockTransport(handle),
    ) as client:
        with pytest.raises(ValueError, match="safe output filename"):
            client.download_media("m1", out_dir)
        with pytest.raises(ValueError, match="safe output filename"):
            client.download_last_frame("m1", out_dir)

    assert list(out_dir.iterdir()) == []

    # An explicit file destination still succeeds even when the server filename is unsafe.
    explicit_media = tmp_path / "explicit.mp4"
    explicit_frame = tmp_path / "explicit-last.png"
    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=_media_transport(raw_filename, payload, frame),
    ) as client:
        assert client.download_media("m1", explicit_media) == explicit_media
        assert client.download_last_frame("m1", explicit_frame) == explicit_frame
    assert explicit_media.read_bytes() == payload
    assert explicit_frame.read_bytes() == frame
