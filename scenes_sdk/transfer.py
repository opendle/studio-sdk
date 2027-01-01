# Generated from the shared SDK runtime. Do not edit this copy.
"""Send a large file in parts, and continue after a failure."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING, Any

from .transport import RETRY_STATUS, ApiError, Transport, error_detail, json_object

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path
    from typing import BinaryIO

    import httpx

_SEND_BLOCK = 1 << 18
_MAX_PART_BYTES = 8 << 20
_PART_TIMEOUT_S = 300.0
_CONFLICT = 409


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file."""
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def _counter(
    on_progress: Callable[[int, int], None] | None, offset: int, size: int
) -> Callable[[int], None] | None:
    """Return what reports the sent bytes of a part as those of the file."""
    if on_progress is None:
        return None

    def on_sent(sent: int) -> None:
        on_progress(offset + sent, size)

    return on_sent


class UploadClient(Transport):
    """A client that sends files to an upload session of the API.

    Each part has a `Content-Range`. The answer to a part gives `received`
    until the file is complete. `bytes */TOTAL` without a body asks for it.
    """

    def _put_part(
        self,
        upload_path: str,
        handle: BinaryIO | None,
        offset: int,
        length: int,
        span: str,
        on_sent: Callable[[int], None] | None = None,
    ) -> httpx.Response | None:
        """Send one part by streaming bounded blocks from HANDLE.

        Return None after a failure that a retry can fix.
        """

        def stream_blocks() -> Iterator[bytes]:
            assert handle is not None
            handle.seek(offset)
            remaining = length
            sent = 0
            while remaining > 0:
                block = handle.read(min(_SEND_BLOCK, remaining))
                if not block:
                    msg = "File shrank during upload."
                    raise OSError(msg)
                remaining -= len(block)
                sent += len(block)
                yield block
                if on_sent is not None:
                    on_sent(sent)

        try:
            return self._send(
                "PUT",
                upload_path,
                retry=False,
                content=b"" if length == 0 else stream_blocks(),
                headers={
                    "Content-Length": str(length),
                    "Content-Range": f"bytes {span}",
                    "Content-Type": "application/octet-stream",
                },
                ok_status=frozenset({_CONFLICT}),
                timeout_s=_PART_TIMEOUT_S,
            )
        except ApiError as exc:
            if exc.status_code in {0, *RETRY_STATUS}:
                return None
            raise

    def _send_parts(
        self,
        path: Path,
        upload_path: str,
        *,
        part_bytes: int,
        on_progress: Callable[[int, int], None] | None = None,
    ) -> dict[str, Any]:
        """Send a file to an upload session and return the stored media.

        After a failed or refused part, the client asks for the received byte
        count and continues from there. ON_PROGRESS gets the sent and total
        byte counts. The sent count goes back when a part is sent again.
        """
        size = path.stat().st_size
        part_limit = max(1, min(part_bytes, _MAX_PART_BYTES))
        offset = 0
        failures = 0

        with path.open("rb") as handle:
            while True:
                length = min(part_limit, size - offset)
                reply = self._put_part(
                    upload_path,
                    handle,
                    offset,
                    length,
                    f"{offset}-{offset + length - 1}/{size}",
                    _counter(on_progress, offset, size),
                )
                if reply is None or reply.status_code == _CONFLICT:
                    if failures >= self.retries:
                        detail = (
                            error_detail(reply) if reply is not None else "no answer"
                        )
                        raise self._error("PUT", upload_path, 0, detail)
                    failures += 1
                    self._sleep(self._backoff(failures))
                    reply = self._put_part(upload_path, None, 0, 0, f"*/{size}")
                    if reply is None or reply.status_code == _CONFLICT:
                        continue
                else:
                    failures = 0
                data = json_object(reply.json())
                if "received" not in data:
                    return data
                offset = int(data["received"])
