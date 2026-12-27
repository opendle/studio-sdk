---
name: studio-release
description: Prepare Scenes.run release packages, check readiness and plan publication with explicit approval.
---

# Release

- Inspect `studio_read_release` and `studio_read_release_plan`. Confirm the project, approved media, artist accounts, channels, time zone and the intent of the user.
- Use `studio_check_release_readiness` for the intended targets. Resolve missing inputs before preparing the package. Check source credits, text, captions, cover and media versions.
- Submit the requested package with `studio_submit_release_package`. Confirm that it is in review. A changed submission may need fresh user approval.
- To plan inside Scenes.run, use `studio_plan_release` with scheduling disabled. Check whether existing slots already affect external publications before any change.
- Obtain explicit authorization for each external publication, schedule, retry or cancellation. Verify the chosen accounts, date and content. Check current delivery status before retrying anything.
