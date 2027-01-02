"""Reusable command parsers, revision builder and review operations."""

from __future__ import annotations

import argparse
import math
from collections import Counter, defaultdict
from pathlib import Path
from time import monotonic
from typing import TYPE_CHECKING, Any

from scenes_sdk._constants import COST_BASES, FILE_ROLES, FileRole, media_role_for
from scenes_sdk.console import emit

if TYPE_CHECKING:
    from scenes_sdk.client import ScenesClient
    from scenes_sdk.models import CostIn, CreateRevisionRequest, RevisionFileIn

MEDIA_ROLES = ("general", "music", "audio", "video", "image", "model_3d", "document")
REVISION_KINDS = (
    "deliverable",
    "start_frame",
    "keyframe",
    "take",
    "board",
    "music_master",
    "audio_comparison",
    "reel",
    "script",
    "cover",
    "thumbnail",
)


def role_files(values: list[str]) -> list[tuple[FileRole, Path]]:
    """Parse `--file ROLE=PATH` values into (role, path) pairs."""
    out = []
    for raw in values:
        role, sep, path = raw.partition("=")
        if not sep or role not in FILE_ROLES or not path:
            raise ValueError(
                f"--file needs ROLE=PATH with a role of {', '.join(FILE_ROLES)}; "
                f"got {raw!r}."
            )
        if not Path(path).is_file():
            raise ValueError(f"--file {raw}: no such file.")
        out.append((role, Path(path)))
    return out


def add_cost_options(p: Any, *, usd_flag: str) -> None:
    """Add the cost ledger options: credits, credit unit, basis."""
    p.add_argument("--credits", type=float, default=None, help="Credits charged.")
    p.add_argument("--credit-unit", default="credits", help="Unit of --credits.")
    p.add_argument(
        "--cost-basis",
        choices=COST_BASES,
        default=None,
        help=f"Ledger basis (default: credits with --credits, else computed with {usd_flag}).",
    )


def add_parsers(sub: Any) -> tuple[argparse.ArgumentParser, Any]:
    """Register common commands. Return submit and media for extensions."""
    p = sub.add_parser(
        "context", help="Summarize project feedback, reviews and timing."
    )
    p.add_argument("project", help="Project ID or slug.")

    p = sub.add_parser("inbox", help="List feedback or wait for owner review.")
    p.add_argument("--project", action="append", help="Project ID or slug.")
    p.add_argument("--status", choices=("open", "resolved", "all"))
    p.add_argument("--shot", action="append", help="Shot ID.")
    p.add_argument("--revision", action="append", help="Revision ID.")
    p.add_argument("--asset-item", action="append", help="Asset item ID.")
    p.add_argument(
        "--since", metavar="CURSOR", help="Read review events after this cursor."
    )
    mode = p.add_mutually_exclusive_group()
    mode.add_argument(
        "--checkpoint", action="store_true", help="Print the current review cursor."
    )
    mode.add_argument(
        "--wait", action="store_true", help="Wait for matching review events."
    )
    p.add_argument(
        "--timeout", type=float, metavar="SECONDS", help="End the wait after this time."
    )

    p = sub.add_parser("submit", help="Upload media and create a Scenes revision.")
    p.add_argument(
        "file_path", metavar="FILE", type=Path, nargs="?", help="Primary file."
    )
    p.add_argument("--project", required=True, help="Project ID or slug.")
    p.add_argument("--stage", required=True)
    p.add_argument("--label", required=True)
    p.add_argument("--shot", default=None, help="Shot ID or shot code (S04).")
    p.add_argument("--kind", choices=REVISION_KINDS, default="deliverable")
    p.add_argument("--status", choices=("draft", "review"), default="review")
    p.add_argument("--notes", default="")
    p.add_argument("--media-id", default=None, help="Use media already in Scenes.")
    p.add_argument(
        "--media-role", choices=MEDIA_ROLES, help="Default: infer from file and stage."
    )
    p.add_argument("--secondary", type=Path, default=None, help="Second file (A/B).")
    p.add_argument("--secondary-media-id", default=None)
    p.add_argument(
        "--file",
        action="append",
        default=[],
        metavar="ROLE=PATH",
        help="Revision file with a role: stem, board, start_frame, caption... (repeat).",
    )
    p.add_argument("--text", default=None, help="Text content file, or - for stdin.")

    p.add_argument("--cost", type=float, default=None, help="Cost in USD.")
    p.add_argument("--provider")
    p.add_argument("--model")
    add_cost_options(p, usd_flag="--cost")
    submit = p

    media = sub.add_parser("media", help="Media files.").add_subparsers(
        dest="media_cmd", required=True
    )
    p = media.add_parser("upload", help="Upload a file to Scenes (chunked).")
    p.add_argument("file", type=Path)
    p.add_argument("--role", choices=MEDIA_ROLES, default="general")
    p = media.add_parser("download", help="Download Scenes media by ID.")
    p.add_argument("media_id")
    p.add_argument("-o", "--output", type=Path, default=Path())
    p.add_argument("--sha256", default=None, help="Expected SHA-256.")
    p.add_argument(
        "--last-frame",
        action="store_true",
        help="The full-size last frame (PNG) of a video, not the file.",
    )

    return submit, media


def validate_submission(args: argparse.Namespace) -> None:
    """Reject missing or ambiguous inputs before uploading anything."""
    if (
        args.file_path is None
        and args.media_id is None
        and args.text is None
        and not args.file
    ):
        raise ValueError("Give a file, --media-id, --file, or --text.")
    if args.file_path is not None and args.media_id is not None:
        raise ValueError("Give a file or --media-id, not both.")

    if args.secondary is not None and args.secondary_media_id is not None:
        raise ValueError("Choose one secondary source.")


def submission(
    args: argparse.Namespace,
    client: ScenesClient,
    *,
    shot_id: str | None,
    attached: list[RevisionFileIn],
    text: str | None,
    recipe: dict[str, Any],
    cost: CostIn | None,
) -> CreateRevisionRequest:
    """Upload the explicitly selected sources and construct the revision."""
    media_id = args.media_id
    if args.file_path is not None:
        media_id = client.upload_media_id(
            args.file_path,
            media_role=args.media_role
            or media_role_for(args.file_path.suffix, args.stage),
        )
    secondary_id = args.secondary_media_id
    if args.secondary is not None:
        secondary_id = client.upload_media_id(
            args.secondary,
            media_role=args.media_role
            or media_role_for(args.secondary.suffix, args.stage),
        )

    from scenes_sdk.models import CreateRevisionRequest

    return CreateRevisionRequest(
        stage=args.stage,
        label=args.label,
        shot_id=shot_id,
        revision_kind=args.kind,
        status=args.status,
        media_id=media_id,
        secondary_media_id=secondary_id,
        files=attached,
        text_content=text,
        notes=args.notes,
        recipe=recipe,
        cost=cost,
    )


def _packages_to_rebuild(client: ScenesClient, project: str) -> list[dict[str, Any]]:
    """Return the packages that left the queue because an input changed."""
    listed = client.list_gpu_tasks(project_id=project, needs_package=True, limit=200)
    return [
        {
            "task_id": task.id,
            "shot": task.shot_code,
            "label": task.label,
            "model": task.model,
            "draft": task.draft,
            "reason": task.rebuild_reason,
        }
        for task in listed.items
        # A Scenes that does not know the filter lists each task.
        if getattr(task, "rebuild_reason", None)
    ]


def _context(client: ScenesClient, project: str) -> dict[str, Any]:
    """Collect a project snapshot without exposing recipes, media URLs or other projects."""
    identity = client.identity()
    # Checkpoint before reading so a decision during the read cannot be missed.
    checkpoint = client.wait_for_review(project_id=[project], timeout_s=0)
    detail = client.project_detail(
        project, "shots", "revision_items", "feedback", "asset_items"
    )
    info = detail["project"]
    shots = {shot["id"]: shot["code"] for shot in detail["shots"]}
    revisions = detail["revisions"]
    counts: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for rev in revisions:
        counts[rev["stage"]][rev["status"]] += 1
    decided = sorted(
        (rev for rev in revisions if rev.get("decided_at")),
        key=lambda rev: rev["decided_at"],
        reverse=True,
    )
    items = {
        item["id"]: item for link in detail["asset_links"] for item in link["items"]
    }
    feedback = {row["id"]: row for row in detail["feedback"]}
    for item in items.values():
        for row in item.get("feedback", []):
            if row.get("project_id") in {None, info["id"]}:
                feedback.setdefault(row["id"], row)
    timing = detail["timing_summary"] or {}
    return {
        "workspace_id": identity.workspace_id,
        "capabilities": identity.capabilities,
        "project": {
            key: info[key]
            for key in (
                "id",
                "slug",
                "display_title",
                "kind",
                "status",
                "stages",
                "version_of",
            )
        },
        "shot_count": len(shots),
        "timing": {key: timing.get(key) for key in ("version", "verified")}
        if timing
        else None,
        "revisions_by_stage": counts,
        "linked_items_in_review": sum(
            item["status"] == "review" for item in items.values()
        ),
        "open_feedback": [
            {
                **{
                    key: row[key]
                    for key in (
                        "id",
                        "author_via",
                        "body",
                        "revision_id",
                        "asset_id",
                        "asset_item_id",
                        "time_start_s",
                        "time_end_s",
                        "region",
                    )
                    if row.get(key) is not None
                },
                "shot": shots.get(row.get("shot_id")),
                "replies": len(row.get("replies") or []),
            }
            for row in feedback.values()
            if row["status"] == "open"
        ],
        "recent_revision_decisions": [
            {
                **{
                    key: rev.get(key)
                    for key in (
                        "id",
                        "stage",
                        "label",
                        "status",
                        "selected",
                        "decided_via",
                        "decision_notes",
                    )
                },
                "shot": shots.get(rev.get("shot_id")),
            }
            for rev in decided[:5]
        ],
        "packages_to_rebuild": _packages_to_rebuild(client, info["id"]),
        "next_cursor": checkpoint.next_cursor,
    }


def _cmd_inbox(args: argparse.Namespace, client: ScenesClient) -> int:
    if args.timeout is not None and (
        not args.wait or not math.isfinite(args.timeout) or args.timeout <= 0
    ):
        msg = "--timeout needs --wait and a positive, finite number of seconds."
        raise ValueError(msg)
    if args.checkpoint and args.since is not None:
        msg = "--checkpoint starts at the current position. Use --since without --checkpoint."
        raise ValueError(msg)
    if not (args.checkpoint or args.wait or args.since is not None):
        from scenes_sdk.transport import json_object

        projects = args.project or []
        if len(projects) > 1 or args.shot or args.revision or args.asset_item:
            msg = "Use --checkpoint, --since or --wait to watch multiple projects or specific items."
            raise ValueError(msg)
        items: list[dict[str, Any]] = []
        cursor: str | None = None
        while True:
            listed = json_object(
                client._call(
                    "GET",
                    "/api/v1/feedback",
                    params={
                        "project_id": projects[0] if projects else None,
                        "status": args.status or "open",
                        "cursor": cursor,
                    },
                )
            )
            items.extend(listed["items"])
            cursor = listed.get("next_cursor")
            if cursor is None:
                break
        emit(items)
        return 0
    if args.status:
        msg = "--status applies to the feedback list."
        raise ValueError(msg)

    from scenes_sdk.client import as_json

    deadline = None if args.timeout is None else monotonic() + args.timeout
    cursor = args.since
    while True:
        remaining = 25.0 if deadline is None else max(0.0, deadline - monotonic())
        page = client.wait_for_review(
            cursor=cursor,
            project_id=args.project,
            shot_id=args.shot,
            revision_id=args.revision,
            asset_item_id=args.asset_item,
            timeout_s=min(25.0, remaining) if args.wait and cursor is not None else 0,
        )
        if page.items or not args.wait:
            emit(as_json(page))
            return 0
        if cursor is not None and deadline is not None and monotonic() >= deadline:
            emit({**as_json(page), "timed_out": True})
            return 3
        cursor = page.next_cursor


def run_shared(args: argparse.Namespace, client: ScenesClient) -> int:
    """Dispatch the context, inbox and media commands."""
    if args.cmd == "context":
        emit(_context(client, args.project))
    elif args.cmd == "inbox":
        return _cmd_inbox(args, client)
    elif args.cmd != "media":
        raise ValueError(f"Unknown command {args.cmd!r}.")
    elif args.media_cmd == "upload":
        from scenes_sdk.client import as_json

        media, reused = client.upload_file(args.file, media_role=args.role)
        emit({**as_json(media), "reused": reused})
    elif args.last_frame:
        print(str(client.download_last_frame(args.media_id, args.output)))
    else:
        print(
            str(
                client.download_media(
                    args.media_id, args.output, expected_sha256=args.sha256
                )
            )
        )
    return 0
