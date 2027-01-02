"""Scenes API client: the generated route methods plus file transfer helpers."""

from __future__ import annotations

import hashlib
import json
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import PureWindowsPath
from typing import TYPE_CHECKING, Any, Literal, NamedTuple, get_args

from scenes_sdk._base import ScenesError, _object, _segment, error_detail
from scenes_sdk._constants import (
    AUDIO_SUFFIXES,
    COST_BASES,
    DOCUMENT_SUFFIXES,
    FILE_ROLES,
    IMAGE_SUFFIXES,
    VIDEO_SUFFIXES,
    CostBasis,
    FileRole,
    MediaRole,
    media_role_for,
)
from scenes_sdk._operations import Operations
from scenes_sdk.models import (
    CostIn,
    CreateRevisionRequest,
    MediaOut,
    MeResponse,
    RevisionFileIn,
    SiteVersionResponse,
)
from scenes_sdk.transfer import sha256_file
from scenes_sdk.transport import as_json as _as_json

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Mapping, Sequence
    from pathlib import Path

    from pydantic import BaseModel

_UPLOAD_BLOCK = 1 << 18
_REMARKS_WORKERS = 4
# A connection can end without a reset. Resume after this time without bytes.
_STALL_S = 60.0

__all__ = [
    "AUDIO_SUFFIXES",
    "COST_BASES",
    "DOCUMENT_SUFFIXES",
    "FILE_ROLES",
    "IMAGE_SUFFIXES",
    "VIDEO_SUFFIXES",
    "CostBasis",
    "FileRole",
    "Identity",
    "MediaRole",
    "ProjectDetail",
    "ScenesClient",
    "Section",
    "UploadResult",
    "as_json",
    "make_cost",
    "media_role_for",
    "revision_key",
]


class UploadResult(NamedTuple):
    """The media row of an upload. `reused` is true when Scenes had the file."""

    media: MediaOut
    reused: bool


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
    """Return a response model as JSON-ready data with Scenes's field names."""
    return dict(_as_json(model))


def revision_key(
    project_id: str, request: CreateRevisionRequest, *, prefix: str = "scenes-sdk/"
) -> str:
    """Return an idempotency key for a revision request: the hash of its body.

    A retry of the same request after a lost answer then gets the same
    revision from Scenes, not a second one.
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
    """Stop when Scenes cut a list: a part must not look like the whole."""
    if cut := [key for key in cursors if data.get(key)]:
        raise ValueError(f"The project is too large for one read ({', '.join(cut)}).")


def _safe_filename(name: str) -> str:
    """Keep only a basename that cannot change the destination drive."""
    filename = name.replace("\\", "/").rsplit("/", 1)[-1]
    if filename in {"", ".", ".."} or PureWindowsPath(filename).drive:
        raise ValueError("Specify a safe output filename.")
    return filename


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


class ScenesClient(Operations):
    """Typed Scenes API client with upload and download helpers."""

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
        Scenes for the received byte count and continues from there.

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
        media = MediaOut.model_validate(
            self._send_parts(
                path,
                session.upload_path,
                part_bytes=session.part_bytes,
                on_progress=on_progress,
            )
        )
        if media.sha256 != digest:
            raise ScenesError(
                "PUT",
                session.upload_path,
                0,
                f"SHA-256 mismatch: local {digest}, Scenes {media.sha256}.",
            )
        return UploadResult(media, reused=False)

    def download_media(
        self, media_id: str, dest: Path, *, expected_sha256: str | None = None
    ) -> Path:
        """Download media to DEST (a file, or a folder for the Scenes file name).

        The client checks the SHA-256 against the Scenes record and against
        EXPECTED_SHA256. It continues with an HTTP range after a dropped
        connection. A file that already has the right hash stays as it is.
        """
        meta = self.read_media(media_id)
        if expected_sha256 and expected_sha256 != meta.sha256:
            raise ScenesError(
                "GET",
                f"/api/v1/media/{media_id}",
                0,
                f"Scenes has SHA-256 {meta.sha256}, expected {expected_sha256}.",
            )
        target = dest / _safe_filename(meta.filename) if dest.is_dir() else dest
        if target.is_file() and sha256_file(target) == meta.sha256:
            return target
        path = f"/api/v1/media/{_segment(media_id)}/content"
        try:
            self.download_file(
                path, target, expected_sha256=meta.sha256, timeout_s=_STALL_S
            )
        except ValueError as exc:
            raise ScenesError("GET", path, 0, str(exc)) from exc
        return target

    def download_last_frame(self, media_id: str, dest: Path) -> Path:
        """Download the full-size last frame (PNG) of a video to DEST.

        DEST is a file, or a folder for `<stem>-last.png`. Scenes makes the
        frame on demand (`GET /api/v1/media/{_segment(media_id)}/last-frame`).
        """
        meta = self.read_media(media_id)
        if dest.is_dir():
            stem = _safe_filename(meta.filename).rsplit(".", 1)[0] or "video"
            target = dest / f"{stem}-last.png"
        else:
            target = dest
        self.download_file(
            f"/api/v1/media/{_segment(media_id)}/last-frame", target, timeout_s=_STALL_S
        )
        return target

    def upload_website(
        self, site_id: str, archive: Path, *, note: str = ""
    ) -> SiteVersionResponse:
        """Upload a ZIP with `index.html` at its root as a new version of a website.

        The version is not live (`POST /api/v1/sites/{site_id}/versions`).
        """
        path = f"/api/v1/sites/{_segment(site_id)}/versions"
        size = archive.stat().st_size
        with archive.open("rb") as body:

            def stream_blocks() -> Iterator[bytes]:
                while block := body.read(_UPLOAD_BLOCK):
                    yield block

            response = self._send(
                "POST",
                path,
                retry=False,
                params={"note": note} if note else None,
                content=stream_blocks(),
                headers={
                    "Content-Type": "application/zip",
                    "Content-Length": str(size),
                },
                timeout_s=600.0,
            )
        return SiteVersionResponse.model_validate_json(response.content)

    def download_website(self, site_id: str, version_id: str, dest: Path) -> Path:
        """Download all files of a website version as the ZIP file DEST."""
        self.download_file(
            f"/api/v1/sites/{_segment(site_id)}/versions"
            f"/{_segment(version_id)}/archive",
            dest,
        )
        return dest

    def _stream_to(self, path: str, part: Path, have: int) -> None:
        """Stream one attempt for subclasses that manage their own partial files."""
        headers = {"Accept-Encoding": "identity"}
        if have:
            headers["Range"] = f"bytes={have}-"
        with self._http.stream("GET", path, headers=headers) as response:
            if not response.is_success:
                response.read()
                raise ScenesError(
                    "GET", path, response.status_code, error_detail(response)
                )
            mode = "ab" if have and response.status_code == 206 else "wb"
            with part.open(mode) as out:
                for block in response.iter_bytes():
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

    def whoami(self) -> dict[str, Any]:
        """Return the identity for `scenes login`, `whoami` and `doctor`."""
        return asdict(self.identity())

    def report_scope(self) -> list[str]:
        """Return the workspace and the user that a report preview belongs to."""
        me = self.read_me()
        return [me["workspace_id"], me["user"]["id"]]

    def resolve_shot_id(self, project_id: str, shot: str) -> str:
        """Return the shot ID for a shot ID or a shot code such as `S04`."""
        if _HEX_ID_RE.match(shot):
            return shot
        for row in self.project_detail(project_id, "shots")["shots"]:
            if str(row.get("code", "")).lower() == shot.lower():
                return str(row["id"])
        raise ScenesError("GET", f"/projects/{project_id}", 404, f"No shot {shot!r}.")

    def _revision_remarks_batches(
        self, project_id: str, ids: list[str]
    ) -> list[dict[str, Any]]:
        """Fetch revision-detail batches concurrently (up to 4 workers), preserving order."""
        if not ids:
            return []
        path = f"/api/v1/projects/{_segment(project_id)}/revision-details"
        batches = [
            ids[start : start + _DETAIL_BATCH]
            for start in range(0, len(ids), _DETAIL_BATCH)
        ]

        def fetch(batch: list[str]) -> list[dict[str, Any]]:
            page = _object(self._call("GET", path, params={"revision_id": batch}))
            return list(page["items"])

        if len(batches) == 1:
            return fetch(batches[0])
        with ThreadPoolExecutor(
            max_workers=min(_REMARKS_WORKERS, len(batches))
        ) as pool:
            return [
                row for batch_rows in pool.map(fetch, batches) for row in batch_rows
            ]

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
        data = _object(
            self._call(
                "GET",
                f"/api/v1/projects/{_segment(project_id)}",
                params={
                    "include": include or ["audio_clips"],
                    "revision_limit": _ALL_ROWS,
                    "feedback_limit": _ALL_ROWS,
                },
            )
        )
        _refuse_cut(data, "revisions_next_cursor", "feedback_next_cursor")
        if "revision_remarks" in named:
            ids = [str(row["id"]) for row in data["revisions"]]
            data["revisions"] = self._revision_remarks_batches(project_id, ids)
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
        data = _object(
            self._call(
                "GET",
                f"/api/v1/projects/{_segment(project_id)}/cut",
                params={"include": ["timing", "audio_clips"]},
            )
        )
        data["revisions"] = [
            row
            for row in self._all_revisions(project_id)
            if row["status"] != "rejected"
            and (row.get("shot_id") or row["stage"] in {"edit", "music"})
        ]
        return ProjectDetail(data)

    def _all_revisions(self, project_id: str) -> list[dict[str, Any]]:
        """Return each revision by stage, the newest version first."""
        rows: list[dict[str, Any]] = []
        cursor: str | None = None
        path = f"/api/v1/projects/{_segment(project_id)}/revisions"
        while True:
            page = _object(
                self._call("GET", path, params={"limit": 500, "cursor": cursor})
            )
            rows.extend(page["items"])
            cursor = page.get("next_cursor")
            if cursor is None:
                break
        rows.sort(key=lambda r: (r["version_number"], r["created_at"]), reverse=True)
        return sorted(rows, key=lambda r: str(r["stage"]))

    def upload_media_id(self, path: Path, *, media_role: MediaRole) -> str:
        """Upload a file (or reuse Scenes's copy) and return the media ID."""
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
