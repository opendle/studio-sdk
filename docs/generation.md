# Connect a generation provider

gpugen runs approved generation work for Studio. When a workspace uses managed generation, Studio handles the executor connection. Only the SDK and optional skills run on the agent's computer. To contribute local hardware, follow [pair a machine](workers.md).

## Owner setup

1. Open the intended workspace over HTTPS. Go to **Settings → Generation** as an administrator.
2. Choose a supported service and follow its access instructions. Check the provider's account, permissions, pricing and billing limits. Enter credentials directly in Studio or complete sign-in yourself. Never send them to an agent.
3. Confirm the provider appears under Generation. Inspect the GPU page for availability and balance. If a reading fails, check account access and retry the balance refresh. Stop if the executor is unavailable.
4. Check **Settings → Infrastructure** before allowing a job. Confirm whether private machines, rented machines or both may receive inputs. Never assume a private worker is available or that a failed local job may rent hardware.

## Agent verification

Run `studio whoami`, then `studio gpu` or call `studio_read_gpu_status`. Inspect `studio_read_provider_balances` when authorized. Keep these responses private. Report only readiness, relevant constraints and any missing permission. No paid test job is needed.

## Private jobs on your machines

Run `studio compute` or call `studio_read_compute` for the workspace preference, machine status and recent jobs. With permission to share the exact file with those devices, use `studio_queue_compute_job` with `media_id`, `kind` (`transcode` or `blender`) and a frame number for Blender. A private job never rents a GPU. Track its ID with `studio_read_compute` and use the output media ID when ready. Check job history before resubmitting after interruptions.

## Submit a generation request

A restricted production token cannot enqueue paid GPU work, modify the paid queue or grant approvals. Check `restricted` in `studio whoami`. For paid work, hand the request to an authorized producer with unrestricted access and leave approval with the owner.

Use `studio_enqueue_gpu_task` or `StudioClient.enqueue_gpu_task`. Check [the request model](../studio_sdk/models.py) against the selected backend. Resolve project and shot IDs, use approved inputs and record each file's Studio media ID, byte size, role and SHA-256. Set `initial_state` to `paused` when preparing a request for later use. Give every distinct request a stable idempotency key.

For a `studio.generation-task/v1` payload, compute `package_sha256` on the payload excluding `review` and `package_sha256`. Use UTF-8 JSON, sorted keys, compact separators, unescaped Unicode and no non-finite numbers. Attach required review evidence for that exact hash. Never invent a review or override.

Explain the provider, model, inputs, resource limits, maximum cost and attempts. Obtain the owner's authorization for the work. The owner grants paid capacity through Studio. Enqueueing and granting an approval are separate operations. Monitor with `studio_read_gpu_task`. If a request times out, inspect the task and retry only the same request with its original key. Review any produced take in Studio.
