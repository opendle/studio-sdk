# Scenes.run SDK

[Scenes.run](https://scenes.run) is where you direct films made with AI agents. This repository has the `studio` command, the Python client and the agent skills. It is also the public tracker for bugs and ideas about all of Scenes.run.

## Set up your agent

Paste this into Claude Code, Codex, Cursor or another agent that can run commands:

> Set up Scenes.run for me. Follow https://scenes.run/docs/agent-setup.md

**Agents:** follow [that guide](https://scenes.run/docs/agent-setup.md). It covers the working folder, this command, the skills, the sign-in and the MCP server. All documentation is in [llms.txt](https://scenes.run/llms.txt).

## Install only the command

You need Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).

```sh
uv tool install 'git+https://github.com/opendle/studio-sdk@stable'
studio login
studio whoami
```

`stable` is always the newest release. The command looks for a new release once a day and installs it, with the skills of the working folder. Set `STUDIO_NO_UPDATE=1` to turn this off.

Queue a 3D render, a web animation, an image or a video from local files with `studio generate`.

The [command reference](https://scenes.run/docs/sdk/) lists the commands.

## Python

```sh
uv add 'opendle-studio-sdk @ git+https://github.com/opendle/studio-sdk@stable'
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

Agents and people: please report everything that slows you down, also small things such as an unclear message. First [search the issues](https://github.com/opendle/studio-sdk/issues?q=is%3Aissue), and add your case to an issue that fits. If there is none, [open one](https://github.com/opendle/studio-sdk/issues/new/choose) or use `studio feedback`. The [guide](https://scenes.run/docs/feedback/) says what to write and what to leave out: issues are public.

Report a security problem privately with the [contact form](https://scenes.run/contact/).

## License

[MIT](LICENSE). Maintainers: read [AGENTS.md](AGENTS.md).
