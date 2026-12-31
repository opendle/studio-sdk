# Scenes.run SDK

[Scenes.run](https://scenes.run) is where you direct films made with AI agents. This repository has the `studio` command, the Python client and the agent skills. It is also the public tracker for bugs and ideas about all of Scenes.run.

## Set up your agent

Paste this into Claude Code, Codex, Cursor or another agent that can run commands:

> Set up Scenes.run for me. Follow https://scenes.run/docs/agent-setup.md

**Agents:** follow [that guide](https://scenes.run/docs/agent-setup.md). It covers the working folder, this command, the skills, the sign-in and the MCP server. All documentation is in [llms.txt](https://scenes.run/llms.txt).

## Install only the command

You need Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```sh
uv tool install 'git+https://github.com/scenes-run/scenes-sdk@stable'
studio login
studio whoami
```

`stable` is always the newest release. The command looks for a new release once a day and installs it, with the skills of the working folder. Set `STUDIO_NO_UPDATE=1` to turn this off.

Queue a 3D render, a web animation, an image or a video from local files with `studio generate`.

Download the data and the files of a workspace with `studio export ./workspace-export`. This needs admin access. Run it again to continue an interrupted export.

The [command reference](https://scenes.run/docs/sdk/) lists the commands.

## Python

```sh
uv add 'opendle-studio-sdk @ git+https://github.com/scenes-run/scenes-sdk@stable'
```

```python
from studio_sdk import StudioClient

with StudioClient.from_env() as studio:
    print(studio.identity().capabilities)
    for project in studio.list_projects()["items"]:
        print(project["id"], project["display_title"])
```

[generate.py](studio_sdk/generate.py) has the functions of `studio generate`:

```python
from pathlib import Path

from studio_sdk import StudioClient, generate

with StudioClient.from_env() as studio:
    queued = generate.render(
        studio, "PROJECT", Path("scene.blend"), shot="S04", start=1, end=120, fps=24
    )
    task = generate.wait(studio, queued.task.id)
    print(task.state, task.revision_id)
```

`from_env` uses `STUDIO_API_TOKEN` when it is set, else the sign-in of `studio login`. The methods are in [_operations.py](studio_sdk/_operations.py) and [client.py](studio_sdk/client.py), the models in [models.py](studio_sdk/models.py), and the contract in [openapi.json](openapi.json). A method takes a model or a mapping. When a request fails, look at `StudioError.status_code` and `StudioError.transition`.

## Report a problem or an idea

Search the documentation and known issues with `studio reports --search 'upload stops'`. Use `studio report --body 'An upload stops at 70 percent. Retrying works.'` to preview a private report. Review it before repeating with `--send PREVIEW_ID`. Run `studio reports` to check for replies. The [reporting guide](https://scenes.run/docs/feedback/) explains agent permissions and how to follow an issue.

Use `studio feedback` only when you want to post on the [public GitHub board](https://github.com/scenes-run/scenes-sdk/issues).

For a security problem, skip search and select **Security** in [Reports](https://app.scenes.run/reports) or use `studio report --kind security --body -`. These reports stay private and skip matching, AI review and GitHub.

## License

[MIT](LICENSE). Maintainers: read [AGENTS.md](AGENTS.md).
