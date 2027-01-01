"""The names, the addresses and the texts of Scenes.run for the shared modules."""

from __future__ import annotations

from scenes_sdk.product_type import Product

GUIDE = """\
- This folder is for films and videos in Scenes.run: https://app.scenes.run.
  Documentation for agents: https://scenes.run/llms.txt
- Read the `scenes` skill in `.agents/skills` before you work in Scenes.run.
  Use the `scenes` MCP server for projects, shots, assets and reviews, and the
  `scenes` command for files, waiting and setup. `scenes doctor` finds problems.
- Keep the local files of a project in `projects/<project slug>/`. Submit work
  to Scenes.run for review: the user decides there, not from local files.
- Only the user approves work, spends money, deletes and publishes.
- When something in Scenes.run fails, confuses you, needs a workaround or is
  missing, report it with the `scenes-feedback` skill, also when it is small.
- When the user corrects you or a task repeats, save the rule below this block
  or as a skill in `.agents/skills/<name>/SKILL.md`."""

NOTES = """

## The user and their work

Not filled in yet. Ask, then replace this line.

## Tools

Not filled in yet. Name each tool, its command and its skill. No credentials.

## Permissions

- Public GitHub issues about Scenes.run: ask each time
"""

PRODUCT = Product(
    name="Scenes.run",
    command="scenes",
    environment="SCENES",
    package="scenes-sdk",
    app_url="https://app.scenes.run",
    site_url="https://scenes.run",
    repository="scenes-run/scenes-sdk",
    marker="scenes.run",
    manifest=".scenes-sdk.json",
    guide=GUIDE,
    notes=NOTES,
    ignore=".env*\nprojects/*/output/\n",
    folders=("projects",),
    components={
        "scenes": "Scenes.run app",
        "sdk": "Python SDK or CLI",
        "skills": "Agent skills",
        "docs": "Documentation",
        "gpugen": "gpugen",
        "gpuserver": "GPU Server",
    },
    client_check="The MCP server `scenes` is connected and `scenes_read_me` names "
    "the same workspace.",
    private_environments=("GPUGEN_", "GPUSERVER_", "SCENES_WORKER_", "STUDIO_"),
)
