---
name: studio-feedback
description: Report a problem with Scenes.run, its MCP tools, the studio command, skills, docs, gpugen or GPU Server. Use it for each bug, unclear message, missing feature or workaround, also when it is small.
---

# Report a problem or an idea

Report what slows you down. An unclear error, a missing field, a wrong page of the documentation or a step that needed three attempts is enough. The maintainers cannot see it otherwise. Finish the task of the user first, or continue it with a workaround, then report.

1. Search: `studio feedback --search 'words from the error or the feature'`.
2. Preview. Nothing is sent yet.
   - The same problem exists: `studio feedback --issue NUMBER --body 'your case'`. Add what is new: your steps, version, or why it matters. A closed issue can get a comment when the problem is back.
   - It is new: `studio feedback --component COMPONENT --kind KIND --title TITLE --body BODY`. Use one issue for each problem. Look at `similar` in the answer again.
3. Check the text. Issues are public, so describe the problem with invented names. Leave out project content, prompts, media, names, IDs, private links, file paths, logs with data, and credentials. The command refuses some of these, but not all.
4. Publish with `--publish PREVIEW_ID` and the same options. Look at **Permissions** in `AGENTS.md`: with "always", publish and tell the user in one line with the link. With "ask each time", or with no entry, show the text and ask. With "never", tell the user about the problem only.

A good body for a bug: what you did, what you expected, what happened with the exact error text, and the workaround. For an idea: what you tried to do, why it is difficult now, and what would help.

If `gh` is missing or not signed in, give the user the `form` link of the preview. Without a GitHub account, they can use https://scenes.run/contact/.

Never publish a security problem. Tell the user to report it at https://scenes.run/contact/.

Feedback about a film belongs in the project, not here.
