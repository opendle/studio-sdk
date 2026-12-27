"""Install the SDK's agent skills into a project, preserving local edits."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

SKILLS = Path(__file__).with_name("skills")


def install(project: Path) -> list[str]:
    """Use a manifest to update copies only if the last install is untouched."""
    root = project.resolve()
    agent_dir = root / ".agents"
    dest = agent_dir / "skills"
    manifest = agent_dir / ".studio-sdk.json"
    if any(p.is_symlink() for p in (agent_dir, dest, manifest)):
        raise ValueError("Choose a project with a local .agents directory.")
    old = json.loads(manifest.read_text("utf-8")) if manifest.is_file() else {}
    planned: dict[str, str] = {}
    for source in sorted(SKILLS.glob("studio*/SKILL.md")):
        name = source.parent.name
        folder = dest / name
        target = folder / "SKILL.md"
        if folder.is_symlink() or target.is_symlink():
            raise ValueError(f"Won't replace a link at {folder}.")
        content = source.read_text("utf-8")
        planned[name] = content
        if target.exists():
            current = target.read_bytes()
            if (
                current != content.encode()
                and old.get(name) != hashlib.sha256(current).hexdigest()
            ):
                raise ValueError(
                    f"Preserve or move the existing skill at {target} before installing."
                )
    if not planned:
        raise ValueError("The installed package has no Studio skills.")
    for name, content in planned.items():
        folder = dest / name
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "SKILL.md").write_bytes(content.encode())
    hashes = {
        name: hashlib.sha256(content.encode()).hexdigest()
        for name, content in planned.items()
    }
    manifest.write_text(json.dumps(hashes, indent=2) + "\n", "utf-8")
    return list(planned)
