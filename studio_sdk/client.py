"""Studio API client: the generated route methods plus file transfer helpers."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Literal, NamedTuple, get_args

import httpx

from studio_sdk._base import RETRY_STATUS, StudioError, _segment, error_detail
from studio_sdk._operations import Operations
from studio_sdk.models import (
    CostIn,
    CreateRevisionRequest,
    MediaOut,
    MeResponse,
    RevisionFileIn,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Mapping, Sequence
    from pathlib import Path

    from pydantic import BaseModel

_BLOCK = 1 << 20
_PART_TIMEOUT_S = 300.0
_SEND_BLOCK = 1 << 18


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(_BLOCK):
            digest.update(block)
    return digest.hexdigest()


class UploadResult(NamedTuple):
    """The media row of an upload. `reused` is true when Studio had the file."""

    media: MediaOut
    reused: bool


MediaRole = Literal[
    "general", "music", "audio", "video", "image", "model_3d", "document"
]

FileRole = Literal[
    "board",
    "stem",
    "start_frame",
    "end_frame",
    "keyframe",
    "caption",
    "subtitle",
    "reference",
    "document",
    "other",
]
FILE_ROLES: tuple[FileRole, ...] = (
    "board",
    "stem",
    "start_frame",
    "end_frame",
    "keyframe",
    "caption",
    "subtitle",
    "reference",
    "document",
    "other",
)
CostBasis = Literal["computed", "billed", "credits", "included"]
COST_BASES: tuple[CostBasis, ...] = ("computed", "billed", "credits", "included")


def make_cost(
    *,
    usd: float | None,
    credits: float | None,
    credit_unit: str | None = None,
    basis: CostBasis | None = None,
    provider: str = "",
    model: str = "",
    note: str = "",
) -> CostIn | None:
    """Return the cost ledger entry of a revision, or None when there is no cost.

    Credits stay credits (`credits`, `credit_unit`); `usd` is a dollar amount.
    The basis defaults to `credits` when there are credits, else `computed`.
    """
    if basis is None:
        if credits is not None:
            basis = "credits"
        elif usd is not None:
            basis = "computed"
        else:
            return None
    if basis == "credits" and credits is None:
        raise ValueError("A cost with basis 'credits' needs the credits.")
    if basis != "included" and usd is None and credits is None:
        raise ValueError(f"A cost with basis {basis!r} needs USD or credits.")
    return CostIn(
        basis=basis,
        amount_usd=usd,
        credits=credits,
        credit_unit=(credit_unit or "credits") if credits is not None else None,
        provider=provider[:80],
        model=model[:120],
        note=note[:1000],
    )


_HEX_ID_RE = re.compile(r"^[0-9a-f]{32}$")


def as_json(model: BaseModel) -> dict[str, Any]:
    """Return a response model as JSON-ready data with Studio's field names."""
    return model.model_dump(mode="json", by_alias=True)


IMAGE_SUFFIXES = frozenset({".png", ".jpg", ".jpeg", ".webp"})
VIDEO_SUFFIXES = frozenset({".mp4", ".mov", ".webm", ".mkv"})
AUDIO_SUFFIXES = frozenset({".wav", ".mp3", ".flac", ".m4a", ".aac", ".ogg", ".opus"})
DOCUMENT_SUFFIXES = frozenset(
    {
        ".json",
        ".txt",
        ".md",
        ".srt",
        ".vtt",
        ".ass",
        ".pdf",
        ".py",
        ".sh",
        ".js",
        ".mjs",
        ".ts",
        ".forma",
    }
)


def media_role_for(suffix: str, stage: str) -> MediaRole:
    """Return the Studio media role of a file from its suffix and the stage."""
    suffix = suffix.lower()
    if suffix in IMAGE_SUFFIXES:
        return "image"
    if suffix in VIDEO_SUFFIXES:
        return "video"
    if suffix in AUDIO_SUFFIXES:
        # Studio cleanup never deletes music audio.
        return "music" if stage == "music" else "audio"
    if suffix in DOCUMENT_SUFFIXES:
        return "document"
    return "general"


def revision_key(
    project_id: str, request: CreateRevisionRequest, *, prefix: str = "studio-sdk/"
) -> str:
    """Return an idempotency key for a revision request: the hash of its body.

    A retry of the same request after a lost answer then gets the same
    revision from Studio, not a second one.
    """
    body = request.model_dump(mode="json", by_alias=True, exclude_unset=True)
    body.pop("idempotency_key", None)
    text = json.dumps(
        {"project": project_id, "body": body},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return prefix + hashlib.sha256(text.encode("utf-8")).hexdigest()


Section = Literal[
    "shots",
    "revisions",
    "revision_items",
    "revision_remarks",
    "timing",
    "feedback",
    "asset_links",
    "asset_items",
    "audio_clips",
]
# The key of the result that each section fills, when it is not its own name.
_SECTION_KEYS: dict[str, str] = {
    "revision_items": "revisions",
    "revision_remarks": "revisions",
    "asset_items": "asset_links",
}
_ALL_ROWS = 5000
_DETAIL_BATCH = 100


def _refuse_cut(data: Mapping[str, Any], *cursors: str) -> None:
    """Stop when Studio cut a list: a part must not look like the whole."""
    if cut := [key for key in cursors if data.get(key)]:
        raise ValueError(f"The project is too large for one read ({', '.join(cut)}).")


class ProjectDetail(dict[str, Any]):
    """A project or cut read with the sections that the caller named.

    Reading a section that the caller did not name is an error, so a missing
    name cannot look like an empty project.
    """

    def __missing__(self, key: str) -> Any:
        """Refuse a key that the read did not ask for."""
        raise KeyError(f"The read did not name the section {key!r}.")

    def get(self, key: str, default: Any = None) -> Any:
        """Return a value; refuse a section that the read did not ask for."""
        if key in {"asset_items", *_SECTION_KEYS.values()} | set(get_args(Section)):
            return self[key]
        return super().get(key, default)


def _joined_links(data: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Return each binding with the name, the kind, and the items of its asset."""
    assets, items = data["assets"], data.get("asset_items") or {}
    sets = data.get("asset_item_sets") or {}
    return [
        {
            **link,
            **{
                f"asset_{key}": assets[link["asset_id"]][key]
                for key in ("name", "kind", "slug", "aliases")
            },
            **(
                {"items": [items[item_id] for item_id in sets[link["item_set"]]]}
                if link.get("item_set") is not None
                else {}
            ),
        }
        for link in data["asset_links"]
    ]


@dataclass(frozen=True, slots=True)
class Identity:
    """The caller that the API token stands for."""

    role: str
    workspace_id: str
    user_name: str
    capabilities: tuple[str, ...]
    restricted: bool = False


class StudioClient(Operations):
    """Typed Studio API client with upload and download helpers."""

    def capabilities(self) -> frozenset[str]:
        """Return the capabilities of the caller in its workspace (`GET /api/v1/me`).

        A call that needs a capability that is not in this set gets 403.
        """
        return frozenset(MeResponse.model_validate(self.read_me()).capabilities)

    def upload_file(
        self,
        path: Path,
        *,
        media_role: str = "general",
        content_type: str | None = None,
        reuse: bool = True,
        on_progress: Callable[[int, int], None] | None = None,
    ) -> UploadResult:
        """Upload a file with the resumable upload API and return its media row.

        With REUSE, a live media row with the same SHA-256 and role is
        returned and nothing is sent. The parts go to the `upload_path` of
        the upload session. After a failed or refused part, the client asks
        Studio for the received byte count and continues from there.

        ON_PROGRESS gets the sent and total byte counts during the transfer.
        The sent count goes back when a part is sent again.
        """
        size = path.stat().st_size
        if size == 0:
            msg = f"{path} is empty."
            raise ValueError(msg)
        digest = sha256_file(path)
        if reuse:
            for row in self.find_media(sha256=digest).items:
                if row.media_role == media_role:
                    return UploadResult(row, reused=True)
        request: dict[str, object] = {
            "filename": path.name,
            "media_role": media_role,
            "total_bytes": size,
        }
        if content_type:
            request["content_type"] = content_type
        session = self.create_media_upload(request)
        media = self._send_parts(
            path, session.upload_path, size, session.part_bytes, on_progress
        )
        if media.sha256 != digest:
            raise StudioError(
                "PUT",
                session.upload_path,
                0,
                f"SHA-256 mismatch: local {digest}, Studio {media.sha256}.",
            )
        return UploadResult(media, reused=False)

    def _put(
        self,
        upload_path: str,
        content: bytes,
        span: str,
        on_sent: Callable[[int], None] | None = None,
    ) -> httpx.Response | None:
        """Send one part. Return None after a failure that a retry can fix."""

        def blocks(report: Callable[[int], None]) -> Iterator[bytes]:
            for start in range(0, len(content), _SEND_BLOCK):
                block = content[start : start + _SEND_BLOCK]
                yield block
                report(start + len(block))

        try:
            return self._send(
                "PUT",
                upload_path,
                retry=False,
                content=blocks(on_sent) if on_sent else content,
                headers={
                    "Content-Length": str(len(content)),
                    "Content-Range": f"bytes {span}",
                    "Content-Type": "application/octet-stream",
                },
                ok_status=frozenset({409}),
                timeout_s=_PART_TIMEOUT_S,
            )
        except StudioError as exc:
            if exc.status_code in {0, *RETRY_STATUS}:
                return None
            raise

    def _send_parts(
        self,
        path: Path,
        upload_path: str,
        size: int,
        part_bytes: int,
        on_progress: Callable[[int, int], None] | None,
    ) -> MediaOut:
        offset = 0
        failures = 0

        def on_sent(sent: int) -> None:
            if on_progress:
                on_progress(offset + sent, size)

        with path.open("rb") as handle:
            while True:
                handle.seek(offset)
                chunk = handle.read(part_bytes)
                answer = self._put(
                    upload_path,
                    chunk,
                    f"{offset}-{offset + len(chunk) - 1}/{size}",
                    on_sent if on_progress else None,
                )
                if answer is None or answer.status_code == 409:
                    if failures >= self.retries:
                        detail = "no answer" if answer is None else error_detail(answer)
                        raise StudioError("PUT", upload_path, 0, detail)
                    failures += 1
                    self._sleep(self.backoff_s * 2**failures)
                    answer = self._put(upload_path, b"", f"*/{size}")
                    if answer is None or answer.status_code == 409:
                        continue
                else:
                    failures = 0
                if answer.status_code == 201:
                    return MediaOut.model_validate(answer.json())
                offset = int(answer.json()["received"])

    def download_media(
        self, media_id: str, dest: Path, *, expected_sha256: str | None = None
    ) -> Path:
        """Download media to DEST (a file, or a folder for the Studio file name).

        The client checks the SHA-256 against the Studio record and against
        EXPECTED_SHA256. It continues with an HTTP range after a dropped
        connection. A file that already has the right hash stays as it is.
        """
        meta = self.read_media(media_id)
        if expected_sha256 and expected_sha256 != meta.sha256:
            raise StudioError(
                "GET",
                f"/api/v1/media/{media_id}",
                0,
                f"Studio has SHA-256 {meta.sha256}, expected {expected_sha256}.",
            )
        filename = meta.filename.replace("\\\\", "/").rsplit("/", 1)[-1]
        if dest.is_dir() and filename in {"", ".", ".."}:
            raise ValueError("Specify a safe output filename.")
        target = dest / filename if dest.is_dir() else dest
        if target.is_file() and sha256_file(target) == meta.sha256:
            return target
        target.parent.mkdir(parents=True, exist_ok=True)
        part = target.with_name(f"{target.name}.part")
        part.unlink(missing_ok=True)
        path = f"/api/v1/media/{_segment(media_id)}/content"
        failures = 0
        while True:
            have = part.stat().st_size if part.exists() else 0
            try:
                self._stream_to(path, part, have)
                break
            except (httpx.TransportError, StudioError) as exc:
                code = exc.status_code if isinstance(exc, StudioError) else 0
                if code not in {0, *RETRY_STATUS} or failures >= self.retries:
                    part.unlink(missing_ok=True)
                    if isinstance(exc, StudioError):
                        raise
                    raise StudioError("GET", path, 0, str(exc)) from exc
                failures += 1
                self._sleep(self.backoff_s * 2**failures)
        got = sha256_file(part)
        if got != meta.sha256:
            part.unlink(missing_ok=True)
            raise StudioError(
                "GET", path, 0, f"SHA-256 mismatch: got {got}, want {meta.sha256}."
            )
        part.replace(target)
        return target

    def download_last_frame(self, media_id: str, dest: Path) -> Path:
        """Download the full-size last frame (PNG) of a video to DEST.

        DEST is a file, or a folder for `<stem>-last.png`. Studio makes the
        frame on demand (`GET /api/v1/media/{_segment(media_id)}/last-frame`).
        """
        meta = self.read_media(media_id)
        stem = (
            meta.filename.replace("\\\\", "/").rsplit("/", 1)[-1].rsplit(".", 1)[0]
            or "video"
        )
        target = dest / f"{stem}-last.png" if dest.is_dir() else dest
        target.parent.mkdir(parents=True, exist_ok=True)
        part = target.with_name(f"{target.name}.part")
        try:
            self._stream_to(f"/api/v1/media/{_segment(media_id)}/last-frame", part, 0)
        except BaseException:
            part.unlink(missing_ok=True)
            raise
        part.replace(target)
        return target

    def _stream_to(self, path: str, part: Path, have: int) -> None:
        headers = {"Range": f"bytes={have}-"} if have else {}
        with self._http.stream("GET", path, headers=headers) as response:
            if not response.is_success:
                response.read()
                raise StudioError(
                    "GET", path, response.status_code, error_detail(response)
                )
            # A server that ignores the range sends the whole file again.
            mode = "ab" if have and response.status_code == 206 else "wb"
            with part.open(mode) as out:
                for block in response.iter_bytes(_BLOCK):
                    out.write(block)

    def identity(self) -> Identity:
        """Return the role, workspace, and capabilities of the API token."""
        data = self.read_me()
        user = data.get("user") or {}
        return Identity(
            role=str(data["role"]),
            restricted=bool(data.get("restricted")),
            workspace_id=str(data["workspace_id"]),
            user_name=str(user.get("name") or ""),
            capabilities=tuple(str(c) for c in data["capabilities"]),
        )

    def resolve_shot_id(self, project_id: str, shot: str) -> str:
        """Return the shot ID for a shot ID or a shot code such as `S04`."""
        if _HEX_ID_RE.match(shot):
            return shot
        for row in self.project_detail(project_id, "shots")["shots"]:
            if str(row.get("code", "")).lower() == shot.lower():
                return str(row["id"])
        raise StudioError("GET", f"/projects/{project_id}", 404, f"No shot {shot!r}.")

    def project_detail(self, project_id: str, *sections: Section) -> ProjectDetail:
        """Return a project with all rows of the named sections, as JSON data.

        `revisions` are full, with the recipe and the text.
        `revision_remarks` adds the agent remarks and the references to them.
        `revision_items` are the list items, without these. `asset_items` are
        the bindings of `asset_links` with the items of their asset.
        """
        named = set(sections)
        own = {"revisions", "revision_remarks", "revision_items"}
        include: list[Any] = [s for s in sections if s not in own]
        if "revision_items" in named or "revision_remarks" in named:
            include.append("revisions")
        # An empty `include` gives the overview, which no command needs.
        answer = self.read_project(
            project_id,
            include=include or ["audio_clips"],
            revision_limit=_ALL_ROWS,
            feedback_limit=_ALL_ROWS,
        )
        data = as_json(answer)
        _refuse_cut(data, "revisions_next_cursor", "feedback_next_cursor")
        if "revision_remarks" in named:
            ids = [str(row["id"]) for row in data["revisions"]]
            data["revisions"] = [
                as_json(row)
                for start in range(0, len(ids), _DETAIL_BATCH)
                for row in self.read_revision_details(
                    project_id, revision_id=ids[start : start + _DETAIL_BATCH]
                ).items
            ]
        elif "revisions" in named:
            data["revisions"] = self._all_revisions(project_id)
        if data.get("asset_links") is not None:
            data["asset_links"] = _joined_links(data)
        keys = {_SECTION_KEYS.get(section, section) for section in sections}
        always = {
            "project",
            "versions",
            "audio_master",
            "cover_media",
            "cut_proxy_revision_id",
            "timing_summary",
        }
        return ProjectDetail({k: v for k, v in data.items() if k in keys | always})

    def cut_detail(self, project_id: str) -> ProjectDetail:
        """Return the cut with its timing, clips, and full revisions, as JSON data."""
        data = as_json(self.read_cut(project_id, include=["timing", "audio_clips"]))
        data["revisions"] = [
            row
            for row in self._all_revisions(project_id)
            if row["status"] != "rejected"
            and (row["shot_id"] or row["stage"] in {"edit", "music"})
        ]
        return ProjectDetail(data)

    def _all_revisions(self, project_id: str) -> list[dict[str, Any]]:
        """Return each revision by stage, the newest version first."""
        rows: list[dict[str, Any]] = []
        cursor: str | None = None
        while True:
            page = self.list_revisions(project_id, limit=500, cursor=cursor)
            rows += [as_json(row) for row in page.items]
            cursor = page.next_cursor
            if cursor is None:
                break
        rows.sort(key=lambda r: (r["version_number"], r["created_at"]), reverse=True)
        return sorted(rows, key=lambda r: str(r["stage"]))

    def upload_media_id(self, path: Path, *, media_role: MediaRole) -> str:
        """Upload a file (or reuse Studio's copy) and return the media ID."""
        return self.upload_file(path, media_role=media_role).media.id

    def revision_files(
        self, entries: Sequence[tuple[FileRole, Path]], *, stage: str
    ) -> list[RevisionFileIn]:
        """Upload each (role, file) and return the revision files in that order."""
        files = []
        for role, path in entries:
            media_id = self.upload_media_id(
                path, media_role=media_role_for(path.suffix, stage)
            )
            files.append(RevisionFileIn(role=role, media_id=media_id, label=path.name))
        return files
