"""Tests for lazy startup, streaming uploads, resumable downloads, and concurrency."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import subprocess
import sys
import threading
import time
import tracemalloc
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any

import httpx
import pytest

import scenes_sdk
from scenes_sdk import ScenesClient, commands, feedback


def test_lazy_init_and_cli_startup_skip_heavy_modules():
    code = (
        "import sys, scenes_sdk; "
        "loaded = set(sys.modules); "
        "assert 'scenes_sdk.models' not in loaded, loaded; "
        "assert 'scenes_sdk._operations' not in loaded; "
        "assert 'scenes_sdk.client' not in loaded; "
        "assert 'pydantic' not in loaded; "
        "assert 'httpx' not in loaded; "
        "assert set(scenes_sdk.__all__) <= set(dir(scenes_sdk))"
    )
    subprocess.run([sys.executable, "-c", code], check=True)

    transport_code = (
        "import sys, scenes_sdk.transport; "
        "loaded = set(sys.modules); "
        "assert 'scenes_sdk.models' not in loaded; "
        "assert 'scenes_sdk._operations' not in loaded; "
        "assert 'scenes_sdk.client' not in loaded; "
        "assert 'pydantic' not in loaded"
    )
    subprocess.run([sys.executable, "-c", transport_code], check=True)

    help_code = (
        "import sys, scenes_sdk.cli as cli; "
        "p = cli._parser(); "
        "loaded = set(sys.modules); "
        "assert 'scenes_sdk.models' not in loaded; "
        "assert 'scenes_sdk._operations' not in loaded; "
        "assert 'pydantic' not in loaded; "
        "assert 'httpx' not in loaded"
    )
    subprocess.run([sys.executable, "-c", help_code], check=True)

    with pytest.raises(AttributeError):
        _ = scenes_sdk.NotARealExport  # type: ignore[attr-defined]


def test_streaming_upload_caps_parts_bounds_heap_and_resumes_on_drop(tmp_path):
    # 10 MiB file with server advertising 64 MiB parts -> capped to 8 MiB + 2 MiB.
    mib = 1024 * 1024
    total_size = 10 * mib
    file_path = tmp_path / "large.bin"
    block = bytes(range(256)) * (mib // 256)
    with file_path.open("wb") as f:
        for _ in range(10):
            f.write(block)
    expected_sha = scenes_sdk.sha256_file(file_path)

    class StreamingUploadTransport(httpx.BaseTransport):
        def __init__(self) -> None:
            self.ranges: list[str] = []
            self.committed = 0
            self.hasher = hashlib.sha256()
            self.dropped_once = False
            self.wire_bytes = 0

        def handle_request(self, request: httpx.Request) -> httpx.Response:
            if request.method == "POST" and request.url.path == "/api/v1/media/uploads":
                return httpx.Response(
                    201,
                    json={
                        "id": "u1",
                        "upload_path": "/api/v1/media/uploads/s1",
                        "upload_url": "https://scenes.example.org/api/v1/media/uploads/s1",
                        "part_bytes": 64 * mib,
                        "max_bytes": 5 * 1024**3,
                        "expires_at": "2030-01-01T00:00:00Z",
                    },
                )
            assert request.method == "PUT"
            cr = request.headers["content-range"]
            self.ranges.append(cr)
            if cr == f"bytes */{total_size}":
                return httpx.Response(
                    202, json={"received": self.committed, "total": total_size}
                )
            span = cr.removeprefix("bytes ").split("/")[0]
            first, last = (int(x) for x in span.split("-"))
            expected_len = last - first + 1
            part_hasher = hashlib.sha256()
            part_seen = 0
            # Stream chunks directly without buffering the whole part in memory.
            for chunk in request.stream:
                self.wire_bytes += len(chunk)
                part_seen += len(chunk)
                # Drop mid-stream during the second part (after 8 MiB is committed).
                if first == 8 * mib and not self.dropped_once and part_seen >= mib:
                    self.dropped_once = True
                    raise httpx.ReadError("mid-stream tcp drop")
                part_hasher.update(chunk)
                self.hasher.update(chunk)
            assert part_seen == expected_len
            assert first == self.committed
            self.committed += part_seen
            if self.committed < total_size:
                return httpx.Response(
                    202, json={"received": self.committed, "total": total_size}
                )
            return httpx.Response(
                201,
                json={
                    "id": "m1",
                    "filename": "large.bin",
                    "media_role": "general",
                    "size_bytes": total_size,
                    "content_type": "application/octet-stream",
                    "created_at": "2030-01-01T00:00:00Z",
                    "url": "/media/m1",
                    "sha256": expected_sha,
                },
            )

    transport = StreamingUploadTransport()
    progress: list[tuple[int, int]] = []
    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=transport,
        sleep=lambda _: None,
    ) as client:
        tracemalloc.start()
        result = client.upload_file(
            file_path,
            reuse=False,
            on_progress=lambda sent, tot: progress.append((sent, tot)),
        )
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    assert result.media.id == "m1"
    # Part 1 (8 MiB) succeeded, Part 2 dropped mid-stream, status probe confirmed 8 MiB,
    # then only Part 2 (2 MiB) was re-sent — never Part 1.
    assert transport.ranges == [
        f"bytes 0-{8 * mib - 1}/{total_size}",
        f"bytes {8 * mib}-{total_size - 1}/{total_size}",
        f"bytes */{total_size}",
        f"bytes {8 * mib}-{total_size - 1}/{total_size}",
    ]
    assert transport.wire_bytes < 12 * mib
    assert peak < 4 * mib
    assert progress[-1] == (total_size, total_size)


class _DropStream(httpx.SyncByteStream):
    def __init__(self, data: bytes, drop_after: int | None = None) -> None:
        self._data = data
        self._drop_after = drop_after

    def __iter__(self):
        chunk_size = 16384
        sent = 0
        while sent < len(self._data):
            end = min(sent + chunk_size, len(self._data))
            if self._drop_after is not None and end > self._drop_after:
                if self._drop_after > sent:
                    yield self._data[sent : self._drop_after]
                raise httpx.ReadError("connection reset mid-stream")
            yield self._data[sent:end]
            sent = end


def test_unified_range_resumed_single_pass_download(tmp_path, monkeypatch):
    payload = b"0123456789abcdef" * 8192  # 128 KiB
    expected_sha = hashlib.sha256(payload).hexdigest()
    drop_at = int(len(payload) * 0.8)
    calls: list[str | None] = []

    class RangeTransport(httpx.BaseTransport):
        def handle_request(self, request: httpx.Request) -> httpx.Response:
            if request.url.path == "/api/v1/media/m1":
                return httpx.Response(
                    200,
                    json={
                        "id": "m1",
                        "filename": "clip.bin",
                        "media_role": "general",
                        "size_bytes": len(payload),
                        "content_type": "application/octet-stream",
                        "created_at": "2030-01-01T00:00:00Z",
                        "url": "/media/m1",
                        "sha256": expected_sha,
                    },
                )
            rng = request.headers.get("range")
            calls.append(rng)
            if rng is None:
                return httpx.Response(
                    200,
                    stream=_DropStream(payload, drop_after=drop_at),
                    headers={"Content-Length": str(len(payload))},
                )
            start = int(rng.removeprefix("bytes=").rstrip("-"))
            tail = payload[start:]
            return httpx.Response(
                206,
                stream=_DropStream(tail),
                headers={
                    "Content-Range": f"bytes {start}-{len(payload) - 1}/{len(payload)}",
                    "Content-Length": str(len(tail)),
                },
            )

    part_reads = 0
    orig_open = Path.open

    def count_part_reads(self_p: Path, mode: str = "r", *a: Any, **kw: Any) -> Any:
        nonlocal part_reads
        if "r" in mode and self_p.name.endswith(".part"):
            part_reads += 1
        return orig_open(self_p, mode, *a, **kw)

    monkeypatch.setattr(Path, "open", count_part_reads)

    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=RangeTransport(),
        sleep=lambda _: None,
    ) as client:
        dest1 = tmp_path / "via_download_file.bin"
        size, got_sha = client.download_file(
            "/api/v1/media/m1/content", dest1, expected_sha256=expected_sha
        )
        assert (size, got_sha) == (len(payload), expected_sha)
        assert dest1.read_bytes() == payload
        assert calls == [None, f"bytes={drop_at}-"]

        calls.clear()
        dest2 = tmp_path / "via_download_media.bin"
        out = client.download_media("m1", dest2, expected_sha256=expected_sha)
        assert out == dest2 and dest2.read_bytes() == payload
        assert calls == [None, f"bytes={drop_at}-"]

    # Single-pass in-flight SHA-256: zero re-reads of `.part` from disk!
    assert part_reads == 0


def test_media_downloads_resume_after_a_minute_without_bytes(tmp_path):
    read_limits = []

    def handle(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/v1/media/m1":
            return httpx.Response(
                200,
                json={
                    "id": "m1",
                    "filename": "clip.mp4",
                    "media_role": "video",
                    "size_bytes": 3,
                    "content_type": "video/mp4",
                    "created_at": "2030-01-01T00:00:00Z",
                    "url": "/media/m1",
                    "sha256": hashlib.sha256(b"one").hexdigest(),
                },
            )
        read_limits.append(request.extensions["timeout"]["read"])
        return httpx.Response(200, content=b"one")

    with ScenesClient(
        "https://scenes.example.org", "example", transport=httpx.MockTransport(handle)
    ) as client:
        client.download_media("m1", tmp_path)
        client.download_last_frame("m1", tmp_path)
    assert read_limits == [60.0, 60.0]


@pytest.mark.parametrize("status", [200, 206])
def test_subclass_resumes_a_prefetched_download(tmp_path, status):
    part = tmp_path / "clip.part"
    part.write_bytes(b"one")

    def handle(request: httpx.Request) -> httpx.Response:
        assert request.headers["Range"] == "bytes=3-"
        if status == 206:
            return httpx.Response(
                206, content=b"two", headers={"Content-Range": "bytes 3-5/6"}
            )
        return httpx.Response(200, content=b"onetwo")

    with ScenesClient(
        "https://scenes.example.org", "example", transport=httpx.MockTransport(handle)
    ) as client:
        client._stream_to("/api/v1/media/m1/content", part, 3)
    assert part.read_bytes() == b"onetwo"


def test_download_fallback_on_200_416_and_hash_mismatch(tmp_path):
    payload = b"hello-world-payload" * 100
    expected_sha = hashlib.sha256(payload).hexdigest()
    mode = {"case": "ignore_range", "attempt": 0}

    class QuirkyTransport(httpx.BaseTransport):
        def handle_request(self, request: httpx.Request) -> httpx.Response:
            mode["attempt"] += 1
            if mode["case"] == "ignore_range":
                if mode["attempt"] == 1:
                    return httpx.Response(
                        200, stream=_DropStream(payload, drop_after=100)
                    )
                # Server ignores Range and replies 200 with full body.
                return httpx.Response(200, stream=_DropStream(payload))
            if mode["case"] == "status_416":
                if mode["attempt"] == 1:
                    return httpx.Response(
                        200, stream=_DropStream(payload, drop_after=100)
                    )
                if mode["attempt"] == 2:
                    assert request.headers.get("range") == "bytes=100-"
                    return httpx.Response(416, json={"detail": "bad range"})
                assert "range" not in request.headers
                return httpx.Response(200, stream=_DropStream(payload))
            return httpx.Response(200, stream=_DropStream(b"corrupted"))

    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=QuirkyTransport(),
        sleep=lambda _: None,
    ) as client:
        dest = tmp_path / "a.bin"
        size, sha = client.download_file(
            "/api/v1/media/m1/content", dest, expected_sha256=expected_sha
        )
        assert (size, sha) == (
            len(payload),
            expected_sha,
        ) and dest.read_bytes() == payload

        mode.update(case="status_416", attempt=0)
        dest2 = tmp_path / "b.bin"
        size2, sha2 = client.download_file(
            "/api/v1/media/m1/content", dest2, expected_sha256=expected_sha
        )
        assert (size2, sha2) == (
            len(payload),
            expected_sha,
        ) and dest2.read_bytes() == payload

        mode.update(case="bad_hash", attempt=0)
        dest3 = tmp_path / "c.bin"
        with pytest.raises(ValueError, match="SHA-256"):
            client.download_file(
                "/api/v1/media/m1/content", dest3, expected_sha256=expected_sha
            )
        assert not dest3.exists() and not dest3.with_name("c.bin.part").exists()


def test_download_website_retries_and_writes_atomically(tmp_path):
    attempts = 0

    def handle(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            return httpx.Response(503, json={"detail": "busy"})
        return httpx.Response(200, content=b"PK\x05\x06" + b"\x00" * 18)

    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=httpx.MockTransport(handle),
        sleep=lambda _: None,
    ) as client:
        dest = tmp_path / "nested" / "site.zip"
        out = client.download_website("s1", "v2", dest)
        assert out == dest and dest.is_file()
        assert not dest.with_name("site.zip.part").exists()
    assert attempts == 2


def test_backoff_uses_equal_jitter_within_bounds():
    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json={})),
        backoff_s=1.0,
    ) as client:
        samples = [client._backoff(2) for _ in range(30)]
        assert all(2.0 <= s <= 4.0 for s in samples)
        assert len(set(samples)) > 1


def test_concurrent_revision_remarks_preserves_order():
    now = "2030-01-01T12:00:00Z"
    ids = [f"rev-{i:03d}" for i in range(250)]
    in_flight = 0
    max_in_flight = 0
    lock = threading.Lock()

    def handle(request: httpx.Request) -> httpx.Response:
        nonlocal in_flight, max_in_flight
        if request.url.path == "/api/v1/projects/p1":
            return httpx.Response(
                200,
                json={
                    "project": {"id": "p1", "title": "Demo"},
                    "versions": [],
                    "audio_master": None,
                    "cover_media": None,
                    "cut_proxy_revision_id": None,
                    "timing_summary": None,
                    "revisions": [{"id": rid} for rid in ids],
                },
            )
        assert request.url.path == "/api/v1/projects/p1/revision-details"
        batch = request.url.params.get_list("revision_id")
        with lock:
            in_flight += 1
            max_in_flight = max(max_in_flight, in_flight)
        try:
            # Earlier batches finish slower to prove ordering is preserved independently
            # of completion order.
            delay = 0.04 if batch[0] == "rev-000" else 0.015
            time.sleep(delay)
        finally:
            with lock:
                in_flight -= 1
        return httpx.Response(
            200,
            json={"items": [{"id": rid, "created_at": now} for rid in batch]},
        )

    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=httpx.MockTransport(handle),
    ) as client:
        detail = client.project_detail("p1", "revision_remarks")

    assert max_in_flight >= 2
    assert [row["id"] for row in detail["revisions"]] == ids


def test_raw_json_helpers_all_revisions_and_inbox():
    def handle(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/v1/projects/p1/revisions":
            cursor = request.url.params.get("cursor")
            if cursor is None:
                return httpx.Response(
                    200,
                    json={
                        "items": [
                            {
                                "id": "r1",
                                "stage": "video",
                                "version_number": 1,
                                "created_at": "2030-01-01T00:00:00Z",
                            },
                            {
                                "id": "r2",
                                "stage": "script",
                                "version_number": 2,
                                "created_at": "2030-01-02T00:00:00Z",
                            },
                        ],
                        "next_cursor": "p2",
                    },
                )
            return httpx.Response(
                200,
                json={
                    "items": [
                        {
                            "id": "r3",
                            "stage": "video",
                            "version_number": 3,
                            "created_at": "2030-01-03T00:00:00Z",
                        }
                    ],
                    "next_cursor": None,
                },
            )
        assert request.url.path == "/api/v1/feedback"
        cursor = request.url.params.get("cursor")
        if cursor is None:
            return httpx.Response(
                200, json={"items": [{"id": "f1", "body": "a"}], "next_cursor": "c2"}
            )
        return httpx.Response(
            200, json={"items": [{"id": "f2", "body": "b"}], "next_cursor": None}
        )

    with ScenesClient(
        "https://scenes.example.org",
        "example",
        transport=httpx.MockTransport(handle),
    ) as client:
        rows = client._all_revisions("p1")
        assert [r["id"] for r in rows] == ["r2", "r3", "r1"]

        args = argparse.Namespace(
            timeout=None,
            wait=False,
            checkpoint=False,
            since=None,
            project=None,
            shot=None,
            revision=None,
            asset_item=None,
            status="open",
        )
        buf = io.StringIO()
        with redirect_stdout(buf):
            assert commands._cmd_inbox(args, client) == 0
        assert json.loads(buf.getvalue()) == [
            {"id": "f1", "body": "a"},
            {"id": "f2", "body": "b"},
        ]


def test_feedback_similar_reuses_single_pooled_client(monkeypatch):
    seen_clients: list[int] = []

    def fake_get(self: httpx.Client, url: str, **kwargs: Any) -> httpx.Response:
        seen_clients.append(id(self))
        page = kwargs["params"]["page"]
        rows = (
            [
                {
                    "number": i,
                    "title": f"Queue issue {i}",
                    "body": "",
                    "state": "open",
                    "comments": 0,
                    "html_url": f"https://example.org/{i}",
                }
                for i in range(100)
            ]
            if page == 1
            else [
                {
                    "number": 101,
                    "title": "Queue view final",
                    "body": "",
                    "state": "open",
                    "comments": 0,
                    "html_url": "https://example.org/101",
                }
            ]
        )
        return httpx.Response(200, json=rows, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx.Client, "get", fake_get)
    found = feedback.similar("queue view")
    assert len(seen_clients) == 2
    assert seen_clients[0] == seen_clients[1]
    assert found
