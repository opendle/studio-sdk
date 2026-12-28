---
name: studio-generation
description: Connect a video generation provider, set up private workers, or prepare and follow generation work in Scenes.run.
---

# Generation

- Follow the [generation guide](https://scenes.run/docs/generation.md) or the [private worker guide](https://scenes.run/docs/workers.md). Have an admin handle provider secrets and pairing links directly. Never collect them in chat.
- Confirm the workspace and inspect `studio_read_gpu_status`, `studio_read_provider_balances` and the compute preference with `studio_read_compute`. Do not start a job just to test a connection.
- Resolve the intended shot and approved references. Check permission to send inputs to the requested machines or providers. Keep private-only work on authorized machines. Never substitute rentals without permission.
- For a private worker job, get permission to share the file with these devices. Then use `studio compute submit scene.blend --frames 12-15` or `studio compute submit video.mov`, or upload the file and call `studio_queue_compute_job`. Track the `job_ids` with `studio compute jobs ID...`, or with `job_id` in `studio_read_compute`. This never rents a GPU.
- These jobs render Blender frames with Cycles, or convert a video to MP4. They do not run browser pages, Blender Python scripts or other code: do that work on your own computer, and tell the user when a scene needs EEVEE.
- Download the results when the jobs complete. Scenes.run can delete a result that nothing uses 24 hours after it arrives. Blender frames are separate PNG files: join them with `ffmpeg`, then submit the video as a revision.
- A restricted production token cannot enqueue paid GPU work. Hand those requests to an authorized producer.
- Review the package and quote provider, model, attempts and cost limits. Submit authorized work with `studio_enqueue_gpu_task` using a stable idempotency key. Choose a paused task for preparation alone. Leave paid approvals to the user.
- Track with `studio_list_gpu_tasks` or `studio_read_gpu_task`. Confirm completion and review the imported revision. Refresh state after interruptions before considering a retry.
