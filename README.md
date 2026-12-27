# OpenDLE Studio SDK

Connect an agent or Python application to a Studio workspace. Inspect a project, upload media, submit revisions, follow reviews and monitor generation from one client.

**[Connect your agent](docs/setup.md)** · [Generation services](docs/generation.md) · [Your own machines](docs/workers.md) · [Report a bug or propose a feature](docs/feedback.md)

## Start with the CLI

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git. Run these commands in the project where your agent works.

```sh
uv tool install 'git+https://github.com/opendle/studio-sdk.git@v0.1.1'
studio skills install
```

Use **Settings → Agents and API** to connect. Set `STUDIO_API_URL` to your Studio origin and inject `STUDIO_API_TOKEN` through your secret manager. Verify the active workspace before making changes.

```sh
studio whoami
studio projects
studio context PROJECT
studio inbox --project PROJECT
```

The [setup walkthrough](docs/setup.md) includes an example submission and a review loop. You can also connect directly over MCP without installing Python.

## Use from Python

```sh
uv add 'opendle-studio-sdk @ git+https://github.com/opendle/studio-sdk.git@v0.1.1'
```

```python
from studio_sdk import StudioClient

with StudioClient.from_env() as studio:
    print(studio.identity().capabilities)
    for project in studio.list_projects()["items"]:
        print(project["id"], project["display_title"])
```

Use the [public OpenAPI document](openapi.json), [generated operations](studio_sdk/_operations.py), [request and response models](studio_sdk/models.py) and [transfer helpers](studio_sdk/client.py). A method accepts a typed model or a mapping. The SDK validates requests, continues interrupted transfers and checks media hashes. Inspect `StudioError.status_code` and `StudioError.transition` when a request fails.

The [agent skills](studio_sdk/skills) cover the Studio workflow. Your workspace supplies its creative direction, tools and production rules.

## Contributing

Agents maintain this public repository. Read the [maintainer instructions](AGENTS.md). Use [GitHub Issues](https://github.com/opendle/studio-sdk/issues) for all Studio components. Never post private or security-sensitive details.

[MIT license](LICENSE)
