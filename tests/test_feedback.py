"""No test contacts GitHub or reads credentials."""

import json
import subprocess

import pytest

from studio_sdk.cli import run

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


def test_preview_and_publish(monkeypatch, capsys):
    calls = []

    def github(args, *, input, env, **kwargs):
        assert args[:2] == ["gh", "api"]
        assert "repos/opendle/studio-sdk/issues" in args
        assert "STUDIO_API_TOKEN" not in env
        calls.append(json.loads(input))
        return subprocess.CompletedProcess(
            args, 0, stdout="https://github.com/opendle/studio-sdk/issues/1\n"
        )

    monkeypatch.setenv("STUDIO_API_TOKEN", "fictional")
    monkeypatch.setattr(subprocess, "run", github)
    assert run(REPORT) == 0
    preview = json.loads(capsys.readouterr().out)
    publish = ["--publish", preview["preview_id"]]
    assert run([*REPORT[:-1], "Changed body", *publish]) == 1
    assert not calls
    assert run(REPORT + publish) == 0
    assert calls == [{"title": preview["title"], "body": preview["body"]}]
    assert json.loads(capsys.readouterr().out)["issue"].endswith("/1")


@pytest.mark.parametrize(
    "value",
    [
        "Bearer fictional",
        "password=example",
        "https://studio.example.org/private",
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
