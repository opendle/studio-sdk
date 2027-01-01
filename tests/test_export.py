"""Exercise `scenes export` with synthetic data and mocked HTTP."""

import hashlib
import io
import json
import zipfile
from collections import Counter

import httpx
import pytest

from scenes_sdk import ScenesClient, cli

NOW = "2030-01-01T00:00:00Z"
PICTURE = b"synthetic picture"
SNAPSHOT = "/api/v1/workspace/export"
AVATAR = "/api/v1/workspaces/w1/avatar"
SITE = "/api/v1/sites/s1/versions/v2/archive"
FILES = {"a1": b"first take", "a2": b"second take"}
PATHS = {"a1": "media/a1-take.png", "a2": "media/a2-take.png"}
SITE_PATH = "sites/s1/version-v2.zip"
ALL_PATHS = {*PATHS.values(), "workspace/avatar.webp", SITE_PATH}


def _content(media_id):
    return f"/api/v1/media/{media_id}/content"


def _archive():
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        archive.writestr("index.html", "Nova")
    return out.getvalue()


def _snapshot():
    def rows(*names, **filled):
        return {**{name: [] for name in names}, **filled}

    return {
        "schema_version": 1,
        "exported_at": NOW,
        "workspace": {
            "id": "w1",
            "name": "Night Shift",
            "slug": "night-shift",
            "created_at": NOW,
            "avatar": {
                "sha256": hashlib.sha256(PICTURE).hexdigest(),
                "size_bytes": len(PICTURE),
                "content_type": "image/webp",
            },
            "avatar_download_path": AVATAR,
        },
        "members": [
            {
                "id": "u1",
                "name": "Mia",
                "email": "mia@example.org",
                "role": "admin",
                "created_at": NOW,
            }
        ],
        "invitations": [
            {
                "id": "i1",
                "email": "leo@example.org",
                "role": "reader",
                "created_at": NOW,
                "expires_at": NOW,
                "accepted_at": None,
            }
        ],
        "projects": rows(
            "shots",
            "revisions",
            "revision_files",
            "recipe_inputs",
            "timings",
            "timing_versions",
            "asset_links",
            "releases",
            "release_slots",
            "public_slug_aliases",
            "publications",
            "publication_metric_snapshots",
            "feedback",
            "feedback_replies",
            "agent_remarks",
            "audio_clips",
            "decisions",
            projects=[{"id": "p1", "title": "Élan"}],
        ),
        "assets": rows(
            "subgroups",
            "items",
            "links",
            "shares",
            "shared_with_workspace",
            "artist_accounts",
            "assembly_versions",
            "assembly_media",
            "model_proxies",
            assets=[{"id": "x1", "name": "Nova"}],
        ),
        "song_drafts": rows("batches", "drafts", "clips"),
        "generation": rows(
            "balances",
            "costs",
            "approvals",
            "runs",
            "run_metrics",
            "instances",
            "tasks",
            "task_inputs",
            "earlier_runs",
            "machines",
            "compute_jobs",
            accounts=None,
        ),
        "sites": rows(
            "names",
            "domains",
            "releases",
            sites=[{"id": "s1", "name": "nova"}],
            versions=[
                {
                    "id": "v1",
                    "site_id": "s1",
                    "number": 1,
                    "archive_download_path": None,
                },
                {
                    "id": "v2",
                    "site_id": "s1",
                    "number": 2,
                    "archive_download_path": SITE,
                },
            ],
        ),
        # Two files of a workspace can have the same name.
        "media": [
            {
                "id": key,
                "filename": "take.png",
                "content_type": "image/png",
                "media_role": "image",
                "sha256": hashlib.sha256(content).hexdigest(),
                "size_bytes": len(content),
                "protected": False,
                "created_at": NOW,
                "download_path": _content(key),
                "optional": False,
            }
            for key, content in FILES.items()
        ],
        # A newer server can add a part.
        "future_part": [{"id": "f1"}],
        "excluded": ["Passwords and API tokens."],
        "notes": ["A note of the server."],
    }


class Server:
    """Answer like the API. A test can replace an answer and count the requests."""

    def __init__(self):
        self.calls = Counter()
        self.answers = {
            SNAPSHOT: lambda: httpx.Response(200, json=_snapshot()),
            AVATAR: lambda: httpx.Response(200, content=PICTURE),
            SITE: lambda: httpx.Response(200, content=_archive()),
            **{
                _content(key): lambda content=content: httpx.Response(
                    200, content=content
                )
                for key, content in FILES.items()
            },
        }

    def fail(self, path, status_code, detail):
        self.answers[path] = lambda: httpx.Response(
            status_code, json={"detail": detail}
        )

    def __call__(self, request):
        assert request.method == "GET"
        assert request.headers["authorization"] == "Bearer example"
        self.calls[request.url.path] += 1
        return self.answers[request.url.path]()


@pytest.fixture
def server(monkeypatch):
    found = Server()
    monkeypatch.setattr(
        ScenesClient,
        "from_env",
        lambda: ScenesClient(
            "https://scenes.example.org",
            "example",
            transport=httpx.MockTransport(found),
            sleep=lambda _seconds: None,
        ),
    )
    return found


@pytest.fixture
def export(server, capsys, tmp_path):
    """Run the command in one folder and return the exit code and both outputs."""

    def run(*options):
        code = cli.run(["export", str(tmp_path / "out"), *options])
        out, err = capsys.readouterr()
        return code, json.loads(out) if out else None, err

    return run


def _json(path):
    return json.loads(path.read_text("utf-8"))


def _states(root):
    return {
        item["path"]: item["status"] for item in _json(root / "manifest.json")["media"]
    }


def test_export_writes_the_data_and_all_files(export, tmp_path):
    root = tmp_path / "out"
    code, summary, progress = export()
    assert code == 0
    assert summary["complete"] is True
    assert summary["folder"] == str(root)
    assert summary["media_summary"] == {"total": 4, "downloaded": 4}
    assert "[4/4]" in progress
    found = {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
    assert found == ALL_PATHS | {
        "README.txt",
        "manifest.json",
        "data/assets.json",
        "data/future-part.json",
        "data/generation.json",
        "data/media.json",
        "data/members.json",
        "data/projects.json",
        "data/sites.json",
        "data/song-drafts.json",
        "data/workspace.json",
    }
    snapshot = _snapshot()
    data = root / "data"
    # The files keep each value, also of a row without a schema.
    assert _json(data / "projects.json") == snapshot["projects"]
    assert _json(data / "assets.json") == snapshot["assets"]
    assert _json(data / "generation.json") == snapshot["generation"]
    assert _json(data / "song-drafts.json") == snapshot["song_drafts"]
    assert _json(data / "sites.json") == snapshot["sites"]
    assert _json(data / "workspace.json") == snapshot["workspace"]
    assert _json(data / "media.json") == snapshot["media"]
    assert _json(data / "future-part.json") == snapshot["future_part"]
    assert _json(data / "members.json") == {
        "members": snapshot["members"],
        "invitations": snapshot["invitations"],
    }
    for key, content in FILES.items():
        assert (root / PATHS[key]).read_bytes() == content
    assert (root / "workspace/avatar.webp").read_bytes() == PICTURE
    with zipfile.ZipFile(root / SITE_PATH) as archive:
        assert archive.read("index.html") == b"Nova"
    readme = (root / "README.txt").read_text("utf-8")
    assert "Passwords and API tokens." in readme
    assert "A note of the server." in readme


def test_export_without_media_reads_only_the_data(export, server, tmp_path):
    code, summary, _ = export("--no-media")
    assert code == 0
    assert summary["include_media"] is False
    assert server.calls == {SNAPSHOT: 1}
    assert _states(tmp_path / "out") == dict.fromkeys(ALL_PATHS, "not_requested")
    # The same folder can get the files later.
    code, summary, _ = export()
    assert code == 0
    assert summary["media_summary"]["downloaded"] == 4


def test_export_continues_after_a_failure(export, server, tmp_path):
    works = server.answers[_content("a2")]
    server.fail(_content("a2"), 403, "Refused.")
    code, summary, _ = export("--quiet")
    assert code == 1
    assert summary["complete"] is False
    assert [item["path"] for item in summary["failed"]] == [PATHS["a2"]]
    assert not (tmp_path / "out" / PATHS["a2"]).exists()

    server.answers[_content("a2")] = works
    server.calls.clear()
    code, summary, progress = export("--quiet")
    assert (code, progress) == (0, "")
    assert summary["complete"] is True
    # Only the ZIP of a website has no known hash, so it comes again.
    assert server.calls == {SNAPSHOT: 1, _content("a2"): 1, SITE: 1}
    assert _states(tmp_path / "out") == {
        PATHS["a1"]: "skipped",
        PATHS["a2"]: "downloaded",
        "workspace/avatar.webp": "skipped",
        SITE_PATH: "downloaded",
    }


def test_export_downloads_a_damaged_file_again(export, server, tmp_path):
    export()
    (tmp_path / "out" / PATHS["a1"]).write_bytes(b"damaged")
    server.calls.clear()
    assert export()[0] == 0
    assert (tmp_path / "out" / PATHS["a1"]).read_bytes() == FILES["a1"]
    assert server.calls[_content("a2")] == 0


def test_a_removed_avatar_or_website_does_not_fail_the_export(export, server, tmp_path):
    server.fail(AVATAR, 404, "Not found.")
    server.fail(SITE, 404, "Not found.")
    code, summary, _ = export()
    assert code == 0
    assert summary["complete"] is True
    assert summary["media_summary"] == {"total": 4, "downloaded": 2, "missing": 2}
    assert len(summary["warnings"]) == 2
    states = _states(tmp_path / "out")
    assert states["workspace/avatar.webp"] == states[SITE_PATH] == "missing"


def test_a_lost_media_file_fails_the_export(export, server):
    server.fail(_content("a1"), 404, "Not found.")
    code, summary, _ = export()
    assert code == 1
    assert summary["failed"][0]["path"] == PATHS["a1"]


def test_export_needs_an_unrestricted_admin(export, server, tmp_path):
    server.fail(SNAPSHOT, 403, "The token needs `administer`.")
    code, summary, message = export()
    assert (code, summary) == (1, None)
    assert "scenes login" in message
    assert "admin API token" in message
    assert not (tmp_path / "out").exists()


def test_other_errors_keep_the_reason_of_the_server(export, server):
    server.fail(SNAPSHOT, 409, "The workspace is closed.")
    code, _, message = export()
    assert code == 1
    assert "The workspace is closed." in message


def test_the_default_folder_names_the_workspace_and_the_day(
    server, capsys, tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    assert cli.run(["export", "--no-media", "--quiet"]) == 0
    capsys.readouterr()
    assert (tmp_path / "scenes-export-night-shift-2030-01-01/manifest.json").is_file()
