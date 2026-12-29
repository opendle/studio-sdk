"""Keep the command and the skills of a working folder up to date.

The newest release is the branch `stable`. A command looks for it once a day,
after its own work, and only when `uv tool install` made the installation.
`STUDIO_NO_UPDATE=1` turns this off.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from importlib.metadata import distribution, version
from pathlib import Path
from typing import Any

from studio_sdk import auth, install

PACKAGE = "opendle-studio-sdk"
REPOSITORY = "https://github.com/scenes-run/scenes-sdk"
SOURCE = f"git+{REPOSITORY}@stable"
_DAY_S = 86400


def _run(*command: str, timeout_s: float) -> str:
    """Run a program without the credentials of the user."""
    env = {
        **{k: v for k, v in os.environ.items() if not k.startswith("STUDIO_")},
        "GIT_TERMINAL_PROMPT": "0",
    }
    result = subprocess.run(
        command, capture_output=True, text=True, env=env, check=False, timeout=timeout_s
    )
    if result.returncode:
        lines = result.stderr.strip().splitlines() or ["no output"]
        msg = f"`{command[0]}` failed: {lines[-1]}"
        raise ValueError(msg)
    return result.stdout


def managed() -> bool:
    """Tell whether `uv tool install` made this installation."""
    return (Path(sys.prefix) / "uv-receipt.toml").is_file()


def installed_commit() -> str | None:
    """Return the Git commit of this installation."""
    text = distribution(PACKAGE).read_text("direct_url.json")
    info = json.loads(text) if text else {}
    commit = info.get("vcs_info", {}).get("commit_id")
    return commit if isinstance(commit, str) else None


def newest_commit() -> str:
    """Return the commit of the newest release."""
    listed = _run("git", "ls-remote", REPOSITORY, "refs/heads/stable", timeout_s=20)
    if not listed:
        raise ValueError(f"{REPOSITORY} has no stable release.")
    return listed.split()[0]


def update() -> dict[str, Any]:
    """Install the newest release. The next command runs it."""
    if not managed():
        msg = f"This is not a uv tool. Install it with: uv tool install '{SOURCE}'"
        raise ValueError(msg)
    current, newest = installed_commit(), newest_commit()
    if current == newest:
        return {"version": version(PACKAGE), "updated": False}
    uv = shutil.which("uv")
    if uv is None:
        raise ValueError("Install uv: https://docs.astral.sh/uv/")
    _run(uv, "tool", "install", "--force", "--reinstall", SOURCE, timeout_s=180)
    return {"previous": version(PACKAGE), "updated": True, "commit": newest}


def _due() -> bool:
    """Tell whether the daily check is due, and count this one."""
    path = auth.config_dir() / "update.json"
    if time.time() - float(auth.read_json(path).get("checked_at", 0)) < _DAY_S:
        return False
    auth.write_private(path, {"checked_at": time.time()})
    return True


def after_command() -> None:
    """Refresh old skills, then look for a new release. Never fail a command."""
    if os.environ.get("STUDIO_NO_UPDATE") or os.environ.get("CI"):
        return
    try:
        folder = install.find_folder(Path.cwd())
        if folder and not install.is_current(folder):
            kept = install.refresh(folder).kept
            note = f" Kept your version of {', '.join(kept)}." if kept else ""
            print(f"studio: updated the skills in {folder}.{note}", file=sys.stderr)
        if managed() and _due() and update()["updated"]:
            print("studio: installed a new version.", file=sys.stderr)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"studio: the automatic update did not run: {exc}", file=sys.stderr)
