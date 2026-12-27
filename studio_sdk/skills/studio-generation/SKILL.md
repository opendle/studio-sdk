---
name: studio-generation
description: Set up gpugen, pair a private machine or manage approved generation work in Studio.
---

# Studio generation

- Follow the [provider setup](https://github.com/opendle/studio-sdk/blob/main/docs/generation.md) or [worker guide](https://github.com/opendle/studio-sdk/blob/main/docs/workers.md). Have the administrator handle provider secrets and pairing links directly. Never collect them in chat.
- Confirm the workspace and inspect `studio_read_gpu_status`, `studio_read_provider_balances` and the compute preference in Settings. Do not start a job just to test a connection.
- Resolve the intended shot and approved references. Check permission to send inputs to the requested machines or providers. Keep private-only work on authorized machines. Never substitute rentals without permission.
- Use `studio_read_compute` for paired machines. With permission to share that file on these devices, `studio_queue_compute_job` requests a private transcode or up to 100 consecutive Blender frames. Set `frame` and `end_frame` inclusively. Track each ID in `job_ids` with `studio_read_compute`. This never rents a GPU.
- A restricted production token cannot enqueue paid GPU work. Hand those requests to an authorized producer.
- Review the package and quote provider, model, attempts and cost limits. Submit authorized work with `studio_enqueue_gpu_task` using a stable idempotency key. Choose a paused task for preparation alone. Leave paid approvals to the owner.
- Track with `studio_list_gpu_tasks` or `studio_read_gpu_task`. Confirm completion and review the imported revision. Refresh state after interruptions before considering a retry.
