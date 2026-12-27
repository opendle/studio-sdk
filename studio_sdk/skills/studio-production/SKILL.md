---
name: studio-production
description: Upload or download Studio media, submit a revision and record its provenance or cost.
---

# Studio production

- Check the project stages, shot and current revision. Inspect `studio context PROJECT`. Preserve existing work unless the owner explicitly requests changes.
- For a local file use `studio media upload FILE --role image` or `studio submit FILE --project PROJECT --stage STAGE --label LABEL`. Add `--status draft` for unfinished work. The default sends a revision for review.
- Attach only requested files. Use `--file ROLE=PATH` for each attachment. Check `studio submit --help` for costs, notes, shot selection and media roles. Use `--recipe FILE` for a reviewed JSON object with tools, versions and inputs. Remove all secrets, local paths and unrelated work.
- Over MCP, upload small files with `studio_upload_media`. For larger media use the SDK's chunked transfer. Call `studio_create_revision` with a stable idempotency key. Preserve that key and exact body on retry.
- Check the resulting revision and attachment IDs. Use `studio media download MEDIA_ID -o DESTINATION` and verify the result when a local copy is requested. Share a Studio link with the owner.
