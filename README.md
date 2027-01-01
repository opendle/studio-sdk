# Scenes.run SDK

[Scenes.run](https://scenes.run) is where you direct films made with AI agents. This repository has the `scenes` command, the Python client and the agent skills. It is also the public tracker for bugs and ideas about all of Scenes.run.

## Set up your agent

Paste this into Claude Code, Codex, Cursor or another agent that can run commands:

> Set up Scenes.run for me. Follow https://scenes.run/docs/agent-setup.md

**Agents:** follow [that guide](https://scenes.run/docs/agent-setup.md). It covers the working folder, this command, the skills, the sign-in and the MCP server. All documentation is in [llms.txt](https://scenes.run/llms.txt).

## Install only the command

You need Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```sh
uv tool install 'git+https://github.com/scenes-run/scenes-sdk@stable'
scenes login
scenes whoami
```

`stable` is always the newest release. The command looks for a new release once a day and installs it, with the skills of the working folder. Set `SCENES_NO_UPDATE=1` to turn this off.

Queue a 3D render, a web animation, an image or a video from local files with `scenes generate`.

Download the data and the files of a workspace with `scenes export ./workspace-export`. This needs admin access. Run it again to continue an interrupted export.

The [command reference](https://scenes.run/docs/sdk/) lists the commands.

## Python

```sh
uv add 'scenes-sdk @ git+https://github.com/scenes-run/scenes-sdk@stable'
```

```python
from scenes_sdk import ScenesClient

with ScenesClient.from_env() as scenes:
    print(scenes.identity().capabilities)
    for project in scenes.list_projects()["items"]:
        print(project["id"], project["display_title"])
```

[generate.py](scenes_sdk/generate.py) has the functions of `scenes generate`:

```python
from pathlib import Path

from scenes_sdk import ScenesClient, generate

with ScenesClient.from_env() as scenes:
    queued = generate.render(
        scenes, "PROJECT", Path("scene.blend"), shot="S04", start=1, end=120, fps=24
    )
    task = generate.wait(scenes, queued.task.id)
    print(task.state, task.revision_id)
```

`from_env` uses `SCENES_API_TOKEN` when it is set, else the sign-in of `scenes login`. The methods are in [_operations.py](scenes_sdk/_operations.py) and [client.py](scenes_sdk/client.py), the models in [models.py](scenes_sdk/models.py), and the contract in [openapi.json](openapi.json). A method takes a model or a mapping. When a request fails, look at `ScenesError.status_code` and `ScenesError.transition`.

## Report a problem or an idea

Search the documentation and known issues with `scenes reports --search 'upload stops'`. Use `scenes report --body 'An upload stops at 70 percent. Retrying works.'` to preview a private report. Review it before repeating with `--send PREVIEW_ID`. Run `scenes reports` to check for replies. The [reporting guide](https://scenes.run/docs/feedback/) explains agent permissions and how to follow an issue.

Use `scenes feedback` only when you want to post on the [public GitHub board](https://github.com/scenes-run/scenes-sdk/issues).

For a security problem, skip search and select **Security** in [Reports](https://app.scenes.run/reports) or use `scenes report --kind security --body -`. These reports stay private and skip matching, AI review and GitHub.

## License

[MIT](LICENSE). Maintainers: read [AGENTS.md](AGENTS.md).
