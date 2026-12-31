"""Exercise the website commands with synthetic data and mocked HTTP."""

import io
import json
import zipfile

import httpx
import pytest

from studio_sdk import StudioClient, cli, websites

NOW = "2030-01-01T00:00:00Z"


def _version(number):
    return {
        "id": f"v{number}",
        "number": number,
        "note": "",
        "size_bytes": 1,
        "file_count": 1,
        "created_at": NOW,
        "created_by": "user",
    }


SITE = {
    "id": "s1",
    "name": "nova",
    "host": "nova.example.org",
    "url": "https://nova.example.org/",
    "title": "Nova",
    "description": "",
    "css": "",
    "links": [],
    "theme": {},
    "contact_enabled": False,
    "enabled": True,
    "online": True,
    "status": "live",
    "problem": "",
    "domains": [],
    "live_version_id": "v1",
    # The order of the answer does not matter.
    "versions": [_version(1), _version(2)],
}


@pytest.fixture
def server(monkeypatch):
    """Answer like the API and keep the requests that change something."""
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as out:
        out.writestr("index.html", "newest")
        out.writestr("css/site.css", "body{}")
    changes = []

    def answer(request):
        path = request.url.path.removeprefix("/api/v1/sites")
        if request.method != "GET":
            changes.append((request.method, path, request))
        if path == "":
            return httpx.Response(200, json={"domain": "x", "items": [SITE]})
        if path == "/s1/versions/v2/archive":
            return httpx.Response(200, content=archive.getvalue())
        if path == "/s1/versions":
            return httpx.Response(201, json={"version": _version(3)})
        if path == "/s1/preview":
            return httpx.Response(200, json={"url": "https://preview.example.org"})
        assert path in ("/s1", "/s1/publish")
        return httpx.Response(200, json={"site": SITE})

    monkeypatch.setattr(
        StudioClient,
        "from_env",
        lambda: StudioClient(
            "https://studio.example.org",
            "example",
            transport=httpx.MockTransport(answer),
        ),
    )
    return changes


def test_pull_change_push(server, tmp_path, capsys):
    folder = tmp_path / "site"
    assert cli.run(["website", "pull", "nova", str(folder)]) == 0
    assert (folder / "css/site.css").read_text() == "body{}"
    assert json.loads(capsys.readouterr().out)["version_id"] == "v2"
    # A second pull would replace local work.
    assert cli.run(["website", "pull", "nova", str(folder)]) != 0

    (folder / "index.html").write_text("changed")
    (folder / ".env").write_text("SECRET=1")
    (folder / ".git").mkdir()
    (folder / ".git/config").write_text("private")
    capsys.readouterr()
    push = ["website", "push", "nova", str(folder), "--note", "A & B", "--preview"]
    assert cli.run(push) == 0
    assert json.loads(capsys.readouterr().out)["preview_url"].startswith("https://")
    (_, path, upload), (_, _, preview) = server
    assert (path, upload.url.params["note"]) == ("/s1/versions", "A & B")
    with zipfile.ZipFile(io.BytesIO(upload.content)) as sent:
        assert sorted(sent.namelist()) == ["css/site.css", "index.html"]
        assert sent.read("index.html") == b"changed"
    assert json.loads(preview.content) == {"version_id": "v3"}


def test_settings_and_publish(server, tmp_path):
    (tmp_path / "settings.json").write_text('{"title": "Nova"}')
    (tmp_path / "release.css").write_text("a{}")
    files = ["--file", str(tmp_path / "settings.json")]
    files += ["--css", str(tmp_path / "release.css")]
    assert cli.run(["website", "settings", "s1", *files]) == 0
    assert cli.run(["website", "publish", "nova", "v2"]) == 0
    assert [(method, path) for method, path, _ in server] == [
        ("PATCH", "/s1"),
        ("POST", "/s1/publish"),
    ]
    assert json.loads(server[0][2].content) == {"title": "Nova", "css": "a{}"}
    assert json.loads(server[1][2].content) == {"version_id": "v2"}


def test_refuse_before_upload(server, tmp_path):
    assert cli.run(["website", "push", "nova", str(tmp_path)]) != 0
    (tmp_path / "index.html").write_text("ok")
    assert cli.run(["website", "push", "other", str(tmp_path)]) != 0
    (tmp_path / "link.txt").symlink_to("/etc/hostname")
    assert cli.run(["website", "push", "nova", str(tmp_path)]) != 0
    assert server == []


def test_unpack_stays_in_the_folder(tmp_path):
    archive = tmp_path / "site.zip"
    with zipfile.ZipFile(archive, "w") as out:
        out.writestr("../outside.txt", "x")
    with pytest.raises(ValueError, match="unsafe"):
        websites.unpack(archive, tmp_path / "site")
