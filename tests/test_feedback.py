"""No test contacts GitHub or reads credentials."""

import json
import subprocess

import httpx
import pytest

from scenes_sdk import feedback
from scenes_sdk.cli import run

REPORT = [
    "feedback",
    "--component",
    "gpugen",
    "--kind",
    "bug",
    "--title",
    "Queue view",
    "--body",
    "Synthetic reproduction",
]


@pytest.fixture(autouse=True)
def issues(monkeypatch):
    """Answer the public list of issues."""
    rows = [
        {"number": 7, "title": "Queue view stays empty", "body": "", "state": "open"},
        {"number": 8, "title": "Other", "body": "The queue", "state": "closed"},
        {"number": 9, "title": "Unrelated", "body": None, "state": "open"},
        {"number": 10, "title": "Queue view", "body": "", "pull_request": {}},
    ]
    for row in rows:
        row |= {"comments": 0, "html_url": f"https://example.org/{row['number']}"}

    def get(self, url, **_):
        assert url == "https://api.github.com/repos/scenes-run/scenes-sdk/issues"
        return httpx.Response(200, json=rows, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx.Client, "get", get)


def test_search_ranks_issues_and_skips_pull_requests(capsys):
    assert run(["feedback", "--search", "the queue view is empty"]) == 0
    found = json.loads(capsys.readouterr().out)["similar"]
    assert [row["issue"] for row in found] == [7, 8]


def test_join_an_issue(monkeypatch, capsys):
    posted = []

    def github(args, *, input, **_):
        posted.append((args, json.loads(input)))
        return subprocess.CompletedProcess(args, 0, stdout="https://example.org\n")

    monkeypatch.setattr(subprocess, "run", github)
    join = ["feedback", "--issue", "7", "--body", "It also happens with a filter."]
    assert run(join) == 0
    preview = json.loads(capsys.readouterr().out)
    assert run([*join, "--publish", preview["preview_id"]]) == 0
    args, payload = posted[0]
    assert "repos/scenes-run/scenes-sdk/issues/7/comments" in args
    assert payload == {"body": preview["body"]}
    # The preview of one issue does not publish to another.
    join[2] = "8"
    assert run([*join, "--publish", preview["preview_id"]]) == 1
    assert len(posted) == 1


def test_public_links_are_allowed_without_a_query():
    text = feedback.PUBLIC.sub("", "See https://scenes.run/docs/mcp.md now.")
    assert not feedback.SENSITIVE.search(text)
    for private in (
        "https://scenes.run/docs?key=example",
        "https://app.scenes.run/projects/example",
        "https://scenes.run.example.org/",
    ):
        assert feedback.SENSITIVE.search(feedback.PUBLIC.sub("", private))


def test_preview_and_publish(monkeypatch, capsys):
    calls = []

    def github(args, *, input, env, **kwargs):
        assert args[:2] == ["gh", "api"]
        assert "repos/scenes-run/scenes-sdk/issues" in args
        assert "SCENES_API_TOKEN" not in env
        calls.append(json.loads(input))
        return subprocess.CompletedProcess(
            args, 0, stdout="https://github.com/scenes-run/scenes-sdk/issues/1\n"
        )

    monkeypatch.setenv("SCENES_API_TOKEN", "fictional")
    monkeypatch.setattr(subprocess, "run", github)
    assert run(REPORT) == 0
    preview = json.loads(capsys.readouterr().out)
    publish = ["--publish", preview["preview_id"]]
    assert run([*REPORT[:-1], "Changed body", *publish]) == 1
    assert not calls
    assert run(REPORT + publish) == 0
    assert calls == [{"title": preview["title"], "body": preview["body"]}]
    assert json.loads(capsys.readouterr().out)["url"].endswith("/1")


@pytest.mark.parametrize(
    "value",
    [
        "Bearer fictional",
        "password=example",
        "https://scenes.example.org/private",
        "gpuserver://join#fictional",
        "copied " + "x-y_" * 10 + "abc",
        "/home/example/test",
        "user@example.org",
    ],
)
def test_block_accidental_private_data(value, capsys):
    assert run([*REPORT[:-1], value]) == 1
    result = capsys.readouterr()
    assert value not in result.err
    assert not result.out


@pytest.mark.parametrize(
    "command",
    [
        ["feedback", "--search", "security problem"],
        [*REPORT, "--title", "Possible data leak"],
        ["feedback", "--issue", "7", "--body", "Security issue in sharing"],
    ],
)
def test_security_stays_off_github(command, monkeypatch, capsys):
    monkeypatch.setattr(
        httpx.Client, "get", lambda *a, **kw: pytest.fail("GitHub lookup")
    )
    assert run(command) == 1
    result = capsys.readouterr()
    assert not result.out
    assert "--kind security" in result.err
