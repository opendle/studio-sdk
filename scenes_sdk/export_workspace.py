"""The `scenes export` command: the data and the files of a workspace as a folder."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from scenes_sdk._base import ScenesError
from scenes_sdk.client import ScenesClient, as_json
from scenes_sdk.workspace_export import (
    ExportMediaItem,
    WorkspaceExportPlan,
    run_workspace_export,
    safe_filename,
)

if TYPE_CHECKING:
    import argparse

    from scenes_sdk.models import WorkspaceExportView

_IMAGE_SUFFIXES = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}
# These parts of the answer do not get a data file with their own name.
_NOT_FILES = frozenset(
    {"schema_version", "exported_at", "invitations", "excluded", "notes"}
)


def _files(data: dict[str, Any]) -> dict[str, Any]:
    """Return the data files. A part that a newer server adds gets one too."""
    files = {
        f"data/{name.replace('_', '-')}.json": value
        for name, value in data.items()
        if name not in _NOT_FILES
    }
    files["data/members.json"] = {
        "members": data["members"],
        "invitations": data["invitations"],
    }
    return files


def _downloads(view: WorkspaceExportView) -> list[ExportMediaItem]:
    """Return all files to download, each at a path that no other file can have."""
    items = [
        ExportMediaItem(
            id=row.id,
            path=f"media/{safe_filename(row.id)}-{safe_filename(row.filename)}",
            download_path=row.download_path,
            sha256=row.sha256,
            size_bytes=row.size_bytes,
            content_type=row.content_type,
            optional=row.optional,
        )
        for row in view.media
    ]
    workspace = view.workspace
    if workspace.avatar is not None and workspace.avatar_download_path is not None:
        kind = str(workspace.avatar["content_type"])
        items.append(
            ExportMediaItem(
                id="avatar",
                path=f"workspace/avatar.{_IMAGE_SUFFIXES.get(kind, 'img')}",
                download_path=workspace.avatar_download_path,
                sha256=workspace.avatar["sha256"],
                size_bytes=workspace.avatar["size_bytes"],
                content_type=kind,
                optional=True,
            )
        )
    items += [
        # The server makes the ZIP on demand, so its size and hash are not known.
        ExportMediaItem(
            id=version.id,
            path=f"sites/{safe_filename(version.site_id)}"
            f"/version-{safe_filename(version.id)}.zip",
            download_path=version.archive_download_path,
            content_type="application/zip",
            optional=True,
        )
        for version in view.sites.versions
        if version.archive_download_path is not None
    ]
    return items


def plan(client: ScenesClient) -> WorkspaceExportPlan:
    """Read the data of the workspace and return what its export contains."""
    try:
        view = client.export_workspace()
    except ScenesError as exc:
        if exc.status_code != 403:
            raise
        msg = (
            "The export needs admin access to the workspace. As a workspace admin, "
            "run `scenes login` and select Admin, or use an admin API token that is "
            "not limited to production."
        )
        raise ScenesError(exc.method, exc.path, 403, msg) from exc
    data = as_json(view)
    return WorkspaceExportPlan(
        workspace_id=view.workspace.id,
        workspace_name=view.workspace.name,
        exported_at=data["exported_at"],
        files=_files(data),
        media=_downloads(view),
        excluded=view.excluded,
        notes=view.notes,
    )


def run(args: argparse.Namespace, client: ScenesClient) -> tuple[dict[str, Any], int]:
    """Export the workspace. Return the summary and the exit code."""
    return run_workspace_export(
        client,
        plan(client),
        args.folder,
        include_media=not args.no_media,
        concurrency=args.concurrency,
        quiet=args.quiet,
    )
