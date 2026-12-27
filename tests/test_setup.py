"""The working folder and the updates keep what the user wrote."""

import json

import pytest

from studio_sdk import install, update
from studio_sdk.cli import run


def test_setup_makes_a_folder_and_keeps_the_text_of_the_user(tmp_path):
    root = tmp_path / "films"
    install.setup(root)
    agents = root / "AGENTS.md"
    assert "studio-feedback" in agents.read_text()
    assert (root / "CLAUDE.md").read_text() == "@AGENTS.md\n"
    assert (root / ".claude/skills/studio/SKILL.md").is_file()

    text = agents.read_text().replace("ask each time", "always")
    old = text.replace("This folder is for films", "An older sentence")
    agents.write_text("My rule.\n\n" + old + "\nMore of mine.\n")
    install.setup(root)
    assert agents.read_text() == "My rule.\n\n" + text + "\nMore of mine.\n"


def test_setup_adds_the_block_to_an_existing_project(tmp_path):
    (tmp_path / "AGENTS.md").write_text("# Mine\n")
    (tmp_path / "CLAUDE.md").write_text("Also mine\n")
    install.setup(tmp_path)
    assert (tmp_path / "AGENTS.md").read_text().startswith("# Mine\n\n" + install.START)
    assert (tmp_path / "CLAUDE.md").read_text() == "Also mine\n"


def test_refresh_updates_only_untouched_skills(tmp_path):
    install.setup(tmp_path)
    skills = tmp_path / ".agents/skills"
    manifest = tmp_path / ".agents" / install.MANIFEST
    data = json.loads(manifest.read_text())
    data["version"] = "0.0.1"
    for name, text in (("studio", "older release"), ("studio-gone", "removed")):
        (skills / name).mkdir(exist_ok=True)
        (skills / name / "SKILL.md").write_text(text)
        data["skills"][name] = install._hash(text.encode())
    manifest.write_text(json.dumps(data))
    (skills / "studio-review/SKILL.md").write_text("my version")
    (skills / "my-style").mkdir()

    assert not install.is_current(tmp_path)
    assert install.refresh(tmp_path).kept == ["studio-review"]
    assert install.is_current(tmp_path)
    assert "older release" not in (skills / "studio/SKILL.md").read_text()
    assert (skills / "studio-review/SKILL.md").read_text() == "my version"
    assert not (skills / "studio-gone").exists()
    assert (skills / "my-style").is_dir()
    # The next release still knows that the user changed this file.
    assert install.refresh(tmp_path).kept == ["studio-review"]


def test_automatic_update_is_daily_and_never_fails_a_command(
    tmp_path, monkeypatch, capsys
):
    calls = []

    def fail():
        calls.append(1)
        raise ValueError("no network")

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(update, "managed", lambda: True)
    monkeypatch.setattr(update, "update", fail)
    update.after_command()
    assert not calls
    monkeypatch.delenv("STUDIO_NO_UPDATE")
    monkeypatch.delenv("CI", raising=False)
    update.after_command()
    update.after_command()
    assert len(calls) == 1
    assert "no network" in capsys.readouterr().err


def test_doctor_names_the_missing_parts(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert run(["doctor"]) == 1
    todo = " ".join(json.loads(capsys.readouterr().out)["todo"])
    assert "studio setup" in todo and "studio login" in todo


def test_home_folder_is_refused(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    with pytest.raises(ValueError, match="home folder"):
        install.setup(tmp_path)
