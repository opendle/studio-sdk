# Report bugs and ideas

[Studio SDK issues](https://github.com/opendle/studio-sdk/issues) are the **public** tracker for Studio, the SDK, agent skills, gpugen and GPU Server. Search for an existing issue first. Keep project review comments inside Studio.

For security concerns, use a private contact with the service operator. Never disclose security details in public issues. Do not attach logs, screenshots, customer assets, prompts, account details, IDs, links, credentials or local paths. Replace examples with invented names and synthetic data.

## With the CLI

Choose a component (`studio`, `sdk`, `skills`, `gpugen`, `gpuserver`) and a kind (`bug`, `feature`, `improvement`). Explain the version, steps, expected and observed result for a bug. Explain the problem and who benefits for an idea.

```sh
studio feedback --component studio --kind improvement \
  --title 'Keep review filters when returning to a project' \
  --body 'After opening a revision and going back, I want the same filter to remain selected.'
```

This prints a local preview. No Studio credentials, diagnostics or workspace data are collected. Read the complete title and body. Automated checks catch some sensitive patterns but cannot recognize every private detail.

Agents must show the owner the exact public issue and wait for explicit authorization. Only then rerun the same command with `--publish PREVIEW_ID`, replacing the ID with the one from the preview. A change to any field requires a new preview. Publishing uses the signed-in [GitHub CLI](https://cli.github.com/) account on github.com. Verify the returned issue URL. If submission times out, look for an existing issue before retrying.

## Without the CLI

Use the [issue forms](https://github.com/opendle/studio-sdk/issues/new/choose). Apply the same review and consent rules.
