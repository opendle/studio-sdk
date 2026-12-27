---
name: studio-generation
description: Connect a video generation provider, set up private workers, or prepare and follow generation work in Scenes.run.
---

# Generation

- Follow the [generation guide](https://scenes.run/docs/generation.md) or the [private worker guide](https://scenes.run/docs/workers.md). Have an admin handle provider secrets and pairing links directly. Never collect them in chat.
- Confirm the workspace and inspect `studio_read_gpu_status`, `studio_read_provider_balances` and the compute preference with `studio_read_compute`. Do not start a job just to test a connection.
- Resolve the intended shot and approved references. Check permission to send inputs to the requested machines or providers. Keep private-only work on authorized machines. Never substitute rentals without permission.
- Use `studio_read_compute` for private workers. With permission to share that file on these devices, `studio_queue_compute_job` requests a private transcode or up to 100 consecutive Blender frames. Set `frame` and `end_frame` inclusively. Track each ID in `job_ids` with `studio_read_compute`. This never rents a GPU.
- A restricted production token cannot enqueue paid GPU work. Hand those requests to an authorized producer.
- Review the package and quote provider, model, attempts and cost limits. Submit authorized work with `studio_enqueue_gpu_task` using a stable idempotency key. Choose a paused task for preparation alone. Leave paid approvals to the user.
- Track with `studio_list_gpu_tasks` or `studio_read_gpu_task`. Confirm completion and review the imported revision. Refresh state after interruptions before considering a retry.
