---
name: scenes-generation
description: Connect a video generation provider, set up private workers, or prepare and follow generation work in Scenes.run.
---

# Generation

- Follow the [generation guide](https://scenes.run/docs/generation.md) or the [private worker guide](https://scenes.run/docs/workers.md). Have an admin handle provider secrets and pairing links directly. Never collect them in chat.
- Confirm the workspace and inspect `scenes_read_gpu_status`, `scenes_read_provider_balances` and the compute preference with `scenes_read_compute`. Do not start a job just to test a connection.
- Resolve the intended shot and approved references. Check permission to send inputs to the requested machines or providers. Keep private-only work on authorized machines. Never substitute rentals without permission.
- To make a version of a shot on private workers, get permission to share the files with these devices, then use one of these commands. They upload the files, build the package and queue it. They never rent a server or approve spending.

  ```sh
  scenes generate render scene.blend --project P --shot S04 --frames 1-120 --fps 24 --wait
  scenes generate browser page/ --project P --shot S04 --frames 0-119 --fps 24 --size 1920x1080 --wait
  scenes generate image --project P --shot S04 --prompt-file prompt.txt --size 1536x864
  scenes generate video --project P --shot S04 --prompt-file prompt.txt --start-frame start.png \
    --audio guide.wav --seconds 5 --review review.json
  ```

- `--dry-run` prints the package and uploads nothing. The package hash needs the uploaded files: when a reviewer needs it, run the upload commands that `--dry-run` names, then `--dry-run` again. `video` needs an independent review of that hash, or `--override REASON` when the user agrees to have none.
- `--wait` exits with 0 when the result is in review, 1 when the task failed or was cancelled, and 3 at `--timeout`. `render --mode hybrid`, and `video` without a suitable worker, wait until the user approves a cloud server.
- The same package is queued once. After a failure, read the error first, then use `--key NAME` to queue it again.
- Blender renders with Cycles from a packed file and runs no scripts: tell the user when a scene needs EEVEE. A web animation is a folder or zip with `index.html` at its root, relative files only and no network. It can define `window.__scene = {ready, seek(seconds)}`: `ready` is an optional promise, and `seek` can return one. A web animation needs a worker with **Web animation** turned on.
- For separate PNG frames or an MP4 conversion, use `scenes compute submit scene.blend --frames 12-15` or `scenes compute submit video.mov`. Track the `job_ids` with `scenes compute jobs ID...`, and download the results: Scenes.run can delete a result that nothing uses 24 hours after it arrives.
- A restricted production token cannot enqueue paid GPU work. Hand those requests to an authorized producer.
- Review the package and quote provider, model, attempts and cost limits. Submit other authorized work with `scenes_enqueue_gpu_task` using a stable idempotency key. Choose a paused task for preparation alone. Leave paid approvals to the user.
- Track with `scenes_list_gpu_tasks` or `scenes_read_gpu_task`. Confirm completion and review the imported revision. Refresh state after interruptions before considering a retry.
