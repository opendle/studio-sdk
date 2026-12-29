"""Private product reports use the authenticated client, never GitHub."""

import io
import json

import httpx
import pytest

from studio_sdk import StudioClient
from studio_sdk.cli import run


@pytest.fixture
def service(monkeypatch):
    state = {
        "policy": "ask",
        "workspace": "demo",
        "posts": [],
        "queries": [],
        "ai": True,
    }

    def handle(request):
        assert request.url.host == "studio.example.org"
        assert request.headers["authorization"] == "Bearer fictional"
        if request.url.path == "/api/v1/me":
            return httpx.Response(
                200, json={"workspace_id": state["workspace"], "user": {"id": "member"}}
            )
        assert request.url.path == "/api/v1/reports"
        if request.method == "GET":
            state["queries"].append(dict(request.url.params))
            return httpx.Response(
                200,
                json={
                    "agent_policy": state["policy"],
                    "ai_enabled": state["ai"],
                    "reports": [],
                    "issues": [],
                    "docs": [],
                    "more": False,
                },
            )
        assert request.method == "POST"
        body = json.loads(request.content)
        state["posts"].append(body)
        return httpx.Response(
            200,
            json={
                "id": "report-1",
                "token_name": "agent",
                "kind": body.get("kind", "bug"),
                "body": body.get("body"),
                "component": "Upload",
                "diagnostics": {},
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T00:00:00Z",
                "issue": None,
                "status": "new",
                "replies": [],
                "suggestion": None,
            },
        )

    monkeypatch.setattr(
        StudioClient,
        "from_env",
        lambda: StudioClient(
            "https://studio.example.org",
            "fictional",
            transport=httpx.MockTransport(handle),
        ),
    )
    return state


def test_reports_lookup(service):
    assert run(["reports", "--search", "upload stalled"]) == 0
    assert service["queries"][-1]["q"] == "upload stalled"
    assert service["queries"][-1]["view"] == "search"
    assert run(["reports", "--issue", "issue-1"]) == 0
    assert service["queries"][-1]["issue_id"] == "issue-1"
    assert run(["reports", "--report", "report-1"]) == 0
    assert service["queries"][-1]["report_id"] == "report-1"
    assert run(["reports", "--view", "features", "--offset", "25"]) == 0
    assert service["queries"][-1]["view"] == "features"
    assert service["queries"][-1]["offset"] == "25"
    assert not service["posts"]


def test_preview_is_bound_to_content_workspace_and_permission(service, capsys):
    text = "An upload stops after the first part."
    command = ["report", "--component", "Upload", "--body", text]
    assert run(command) == 0
    preview = json.loads(capsys.readouterr().out)
    assert preview["report"]["body"] == text
    assert preview["agent_policy"] == "ask"
    assert not service["posts"]
    assert "q" not in service["queries"][0]
    send = ["--send", preview["preview_id"]]
    assert run(command + ["--allow-ai"] + send) == 1
    assert run([*command[:-1], text + " On retry."] + send) == 1
    service["workspace"] = "elsewhere"
    assert run(command + send) == 1
    service["workspace"] = "demo"
    service["policy"] = "always"
    assert run(command + send) == 1
    service["policy"] = "never"
    assert run(command + send) == 1
    assert not service["posts"]
    service["policy"] = "ask"
    assert run(command + send) == 0
    assert service["posts"] == [{**preview["report"], "confirmed": True}]
    assert not service["posts"][0]["allow_ai"]


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (
            ["--kind", "security", "--reply", "report-1", "--body", "Still happening."],
            {
                "report_id": "report-1",
                "kind": "security",
                "body": "Still happening.",
                "confirmed": False,
            },
        ),
        (
            ["--issue", "issue-1"],
            {"issue_id": "issue-1", "body": "", "confirmed": False},
        ),
        (
            ["--reply", "report-1", "--body", "Also in Firefox."],
            {"report_id": "report-1", "body": "Also in Firefox.", "confirmed": False},
        ),
        (
            [
                "--body",
                "Please allow pausing uploads",
                "--kind",
                "feature",
                "--allow-ai",
            ],
            {
                "body": "Please allow pausing uploads",
                "kind": "feature",
                "component": "",
                "allow_ai": True,
                "confirmed": True,
            },
        ),
    ],
)
def test_follow_reply_and_opt_in(service, capsys, args, expected):
    service["policy"] = "always"
    assert run(["report", *args]) == 0
    preview = json.loads(capsys.readouterr().out)
    assert run(["report", *args, "--send", preview["preview_id"]]) == 0
    assert service["posts"] == [expected]
    assert json.loads(capsys.readouterr().out)["id"] == "report-1"


@pytest.mark.parametrize(
    ("options", "message"),
    [
        (["--kind", "security"], "A private file appeared in another workspace."),
        ([], "I noticed a security issue with sharing."),
    ],
)
def test_security_report_skips_search_and_ai(
    service, capsys, monkeypatch, options, message
):
    command = ["report", *options, "--body", "-"]
    monkeypatch.setattr("sys.stdin", io.StringIO(message))
    assert run(command) == 0
    preview = json.loads(capsys.readouterr().out)
    assert not service["posts"]
    assert preview["report"]["kind"] == "security"
    monkeypatch.setattr("sys.stdin", io.StringIO(message))
    assert run([*command, "--send", preview["preview_id"]]) == 0
    assert all(q == {"view": "mine"} for q in service["queries"])
    assert service["posts"] == [
        {
            "body": message,
            "kind": "security",
            "component": "",
            "allow_ai": False,
            "confirmed": True,
        }
    ]
    assert json.loads(capsys.readouterr().out)["kind"] == "security"


@pytest.mark.parametrize(
    "cmd",
    [
        ["reports", "--search", "token=example"],
        ["reports", "--search", "security breach"],
        ["report", "--kind", "security", "--body", "Sensitive report", "--allow-ai"],
        ["report", "--kind", "security", "--issue", "issue-1"],
        ["report", "--issue", "issue-1", "--body", "Security flaw in the account menu"],
        ["report", "--kind", "security", "--body", "Bearer fictional"],
        ["report", "--body", "Bearer fictional"],
        ["report", "--issue", "issue-1", "--allow-ai"],
        ["report", "--body", "x" * 3001],
    ],
)
def test_reject_before_sending(service, cmd):
    assert run(cmd) == 1
    assert not service["queries"] and not service["posts"]


def test_disabled_ai_requires_new_preview(service):
    service["ai"] = False
    assert run(["report", "--body", "Uploads stall at 30 percent", "--allow-ai"]) == 1
    assert not service["posts"]
