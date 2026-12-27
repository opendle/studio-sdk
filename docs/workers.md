# Connect your own machine

A paired computer requests media jobs from your Studio workspace over HTTPS.
It needs no inbound port, cloud provider account, bucket credentials or Studio
API token. Use a machine you control, in a workspace whose members and files
you trust. A worker receives source files. Blender runs with automatic script
execution disabled, but opening an untrusted scene still carries risk.

## Before you pair

1. Confirm the workspace and open **Settings → Infrastructure → Pair a worker**
   as a workspace administrator.
2. Choose one of the setups below. Prepare the machine before creating a link.
   Each link works once and expires after ten minutes.
3. If an agent helps, have it prepare the command or check your installation.
   Handle pairing yourself. Keep the link out of chat, process arguments,
   logs, screenshots, repositories and issues.

## Apple silicon Mac

Use macOS 15 or later. Download **GPU Server** from the
[official worker release](https://github.com/opendle/studio-sdk/releases/tag/worker-macos)
when available. If the first release is pending, use a supported Linux
worker or wait for a signed installer. Keep Gatekeeper enabled.

1. Open the disk image. Install GPU Server in Applications and open it.
2. In Studio, select **macOS → Create pairing link → Open GPU Server**.
   Alternatively, copy the link and use **Paste Link** in the app.
3. Verify the Studio host, choose a machine name and press **Pair**.
   The menu bar shows the worker state. The app can pause on battery.
   Rendering becomes available after Blender installation and the hardware probe.

## Docker on Linux

Use an AMD64 or ARM64 host. The volume contains a private device credential.
Use a separate named volume and container for each worker. Keep them private
and exclude the volume from shared backups.

Pull the current image and start the pairing prompt. Replace `edit-1` with
your worker name. Use up to 96 letters, digits, dots, underscores or hyphens,
starting with a letter or digit.

```sh
docker pull ghcr.io/opendle/gpuserver-worker:latest
docker run --rm -it -v studio-worker:/data \
  ghcr.io/opendle/gpuserver-worker:latest pair --name edit-1
```

In Studio, select **Docker · Linux → Create pairing link → Copy pairing link**.
Paste it at the hidden prompt and press Enter. After pairing succeeds, start
the worker with the same volume.

```sh
docker run -d --name studio-worker --restart unless-stopped --init \
  --cap-drop ALL --security-opt no-new-privileges \
  -v studio-worker:/data:ro \
  ghcr.io/opendle/gpuserver-worker:latest studio-worker
```

For hardware acceleration, add the applicable options **before the image name**
in the start command. The worker tests the hardware before advertising it.

- NVIDIA with the NVIDIA Container Toolkit uses
  `--gpus all -e NVIDIA_DRIVER_CAPABILITIES=compute,graphics,utility,video`.
- Intel video encoding uses
  `--device /dev/dri/renderD128 --group-add "$(stat -c %g /dev/dri/renderD128)" -e LIBVA_DRIVER_NAME=iHD`
  when this render device belongs to the Intel GPU.

Use `docker stop studio-worker` to stop and `docker start studio-worker`
to resume. To update, wait for active work to finish, pull the image, stop
and remove the old container, then repeat the start command with the original
volume. Keep the volume until you revoke the device.

## Check the connection

Wait for the first hardware probe to finish. Check **Infrastructure** for an
online machine and its supported operations. A first GPU probe can take several
minutes. Before submitting media, confirm you may send it to these devices.
Use self-contained videos or trusted, packed Blender scenes. External file
paths on your computer are unavailable to the worker.

If pairing fails, verify the Studio host and clock and create a fresh link.
If a Docker worker stays offline, check `docker logs --tail 30 studio-worker`
locally and verify outbound HTTPS access. If a credential may have leaked,
disconnect the device in Studio, stop the worker and pair again with a
new link. Disconnecting in Studio revokes its access even when it is offline.
