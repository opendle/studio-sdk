---
name: studio-recording
description: Write or revise a timed screen recording script for ScenesRecorder or the Scenes.run prompter, submit it to a project, and match takes and voice-over to its lines.
---

# Recording scripts

## Write one cue per take

Check the project's stages, existing script, shots and voice-over clips. Write Markdown with a short label, the spoken words in `Say:` and the screen action in `Show:`. Save the Markdown without the surrounding code fences.

```markdown
### [4s] B1-L1 — Open the timeline
Say: The timeline shows the shots in playback order.
Show: Open **Timeline** and pause on the first shot.

### [5s] B1-L2 — Check the cut
Say: Play the first two shots to see where the scene changes.
Show: Start playback and stop just after the first cut.
```

- Put the estimated speaking time in brackets. Allow time for the action. Split a cue if the presenter would have to rush.
- Start each label with a unique ID such as `B1-L1`. Keep it when moving or revising the line. Give inserted lines fresh IDs. Match each voice-over clip's `line_id` to its cue so ScenesRecorder can use the clip timing.
- A Markdown table with `Line ID`, `Duration`, `Say` and `Show` also works. Use one row per cue. Without a duration, the parser estimates it from the spoken words.

## Submit the script

For a local script, give the user the `.md` file. For a project, use the project's script stage and submit the Markdown as revision text. ScenesRecorder reads `text_content` and skips attachment-only revisions.

```sh
studio submit --project PROJECT --stage script --kind script --label 'Timeline demo' --text demo.md
```

Over MCP, call `studio_create_revision` with `project_id` and a `body` containing `stage`, `label`, `revision_kind: "script"`, `text_content` and a new `idempotency_key`. Retry with the same key and unchanged body. Both methods default to review. Use `draft` for unfinished work.

Give the user the link `https://app.scenes.run/prompter/revisions/ID`. Replace `ID` with `id` from the CLI or `revision.id` from MCP. In ScenesRecorder, select the project and script.

## Match the recording

- ScenesRecorder uploads each take to a shot with the line ID as its code. Check existing takes and review status before asking for a retake.
- For a continuous recording, use **Copy timings** from the web prompter. Match each label to its cue and use the recorded `start_s` and `duration_s` from the first tap. Flag lines with missing times.
