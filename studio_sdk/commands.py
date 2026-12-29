"""Reusable command parsers, revision builder and review operations."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from time import monotonic
from typing import Any

from studio_sdk.client import (
    COST_BASES,
    FILE_ROLES,
    FileRole,
    StudioClient,
    as_json,
    media_role_for,
)
from studio_sdk.feedback import SENSITIVE, looks_like_security
from studio_sdk.models import CostIn, CreateRevisionRequest, RevisionFileIn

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


def emit(data: Any) -> None:
    """Emit one JSON value on standard output."""
    print(json.dumps(data, indent=2, ensure_ascii=False, default=str))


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
        "reports",
        help="Read your private reports or find documentation and published issues.",
    )
    target = p.add_mutually_exclusive_group()
    target.add_argument(
        "--search",
        metavar="KEYWORDS",
        help="Use short, non-sensitive terms. Search terms go in the request URL.",
    )
    target.add_argument("--report", metavar="ID", help="Read one of your reports.")
    target.add_argument("--issue", metavar="ID", help="Read a published issue.")
    target.add_argument(
        "--view", choices=("mine", "issues", "features"), default="mine"
    )
    p.add_argument("--offset", type=int, default=0)
    p = sub.add_parser(
        "report",
        help="Preview a private report, follow a known issue or reply.",
        description="Show a private Scenes.run report before sending. Keep project content, identifiers and credentials out.",
    )
    target = p.add_mutually_exclusive_group()
    target.add_argument("--issue", metavar="ID", help="Follow this published issue.")
    target.add_argument(
        "--reply", metavar="ID", help="Add a private reply to a report."
    )
    p.add_argument(
        "--kind",
        choices=("bug", "feature", "improvement", "question", "security"),
        default="bug",
        help="Choose security to keep a report out of matching and AI review.",
    )
    p.add_argument("--component", default="", help="Affected feature or tool.")
    p.add_argument("--body", default="", help="Description or reply, or - for stdin.")
    p.add_argument(
        "--allow-ai",
        action="store_true",
        help="Only with permission, let OpenAI review this redacted report.",
    )
    p.add_argument(
        "--send",
        metavar="PREVIEW_ID",
        help="Send exactly the preview after obtaining the required approval.",
    )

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

    p = sub.add_parser("submit", help="Upload media and create a Studio revision.")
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
    p.add_argument("--media-id", default=None, help="Use media already in Studio.")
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
    p = media.add_parser("upload", help="Upload a file to Studio (chunked).")
    p.add_argument("file", type=Path)
    p.add_argument("--role", choices=MEDIA_ROLES, default="general")
    p = media.add_parser("download", help="Download Studio media by ID.")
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
    client: StudioClient,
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


def _packages_to_rebuild(client: StudioClient, project: str) -> list[dict[str, Any]]:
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
        # A Studio that does not know the filter lists each task.
        if getattr(task, "rebuild_reason", None)
    ]


def _context(client: StudioClient, project: str) -> dict[str, Any]:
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


def _cmd_inbox(args: argparse.Namespace, client: StudioClient) -> int:
    if args.timeout is not None and (
        not args.wait or not math.isfinite(args.timeout) or args.timeout <= 0
    ):
        msg = "--timeout needs --wait and a positive, finite number of seconds."
        raise ValueError(msg)
    if args.checkpoint and args.since is not None:
        msg = "--checkpoint starts at the current position. Use --since without --checkpoint."
        raise ValueError(msg)
    if not (args.checkpoint or args.wait or args.since is not None):
        projects = args.project or []
        if len(projects) > 1 or args.shot or args.revision or args.asset_item:
            msg = "Use --checkpoint, --since or --wait to watch multiple projects or specific items."
            raise ValueError(msg)
        items: list[dict[str, Any]] = []
        cursor: str | None = None
        while True:
            listed = client.list_feedback(
                project_id=projects[0] if projects else None,
                status=args.status or "open",
                cursor=cursor,
            )
            items += [as_json(item) for item in listed.items]
            cursor = listed.next_cursor
            if cursor is None:
                break
        emit(items)
        return 0
    if args.status:
        msg = "--status applies to the feedback list."
        raise ValueError(msg)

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


def _list_reports(args: argparse.Namespace, client: StudioClient) -> dict[str, Any]:
    """Never copy a full report into a search URL."""
    query = args.search
    if query and looks_like_security(query):
        raise ValueError(
            "Skip search for security problems. Use studio report --kind security --body -."
        )
    if query is not None and (
        not query.strip() or len(query) > 160 or SENSITIVE.search(query)
    ):
        raise ValueError("Search with short, non-sensitive keywords.")
    return as_json(
        client.list_reports(
            view="search" if query else args.view,
            q=query,
            report_id=args.report,
            issue_id=args.issue,
            offset=args.offset,
        )
    )


def _report(args: argparse.Namespace, client: StudioClient) -> dict[str, Any]:
    """Bind a private send to the exact preview, destination and current policy."""
    text = sys.stdin.read(3001) if args.body == "-" else args.body
    if not text.strip() and not args.issue:
        raise ValueError(
            "Describe the problem with --body or follow an issue with --issue."
        )
    if len(text) > (2000 if args.reply else 3000) or len(args.component) > 80:
        raise ValueError(
            "Use up to 3,000 characters for reports, 2,000 for replies and 80 for the component."
        )
    if SENSITIVE.search(text + "\n" + args.component):
        raise ValueError("Remove private details, links, credentials and identifiers.")
    security = args.kind == "security" or looks_like_security(text)
    if security and (args.allow_ai or args.issue):
        raise ValueError("Security reports cannot use --allow-ai or --issue.")
    if args.allow_ai and (args.issue or args.reply):
        raise ValueError("AI review is available only for a new report.")
    policy = client.list_reports(
        view="mine" if security else "issues", issue_id=args.issue, report_id=args.reply
    )
    if policy.agent_policy == "never":
        raise ValueError("The user has disabled agent reports.")
    if args.allow_ai and not policy.ai_enabled:
        raise ValueError(
            "AI review is currently unavailable. Omit --allow-ai to report without it."
        )
    body: dict[str, Any] = {"body": text.strip()}
    if args.reply:
        body["report_id"] = args.reply
        if security:
            body["kind"] = "security"
    elif args.issue:
        body["issue_id"] = args.issue
    else:
        body.update(
            kind="security" if security else args.kind,
            component=args.component,
            allow_ai=args.allow_ai,
        )
    me = client.read_me()
    scope = [client.api_url, me["workspace_id"], me["user"]["id"], policy.agent_policy]
    preview = hashlib.sha256(
        json.dumps([scope, body], ensure_ascii=False).encode()
    ).hexdigest()[:20]
    ask = policy.agent_policy == "ask" or args.allow_ai
    if args.send is None:
        return {
            "report": body,
            "preview_id": preview,
            "agent_policy": policy.agent_policy,
            "next": (
                "Show this exact report and get permission before using --send PREVIEW_ID."
                if ask
                else "Use --send PREVIEW_ID to send this private report."
            ),
        }
    if args.send != preview:
        raise ValueError(
            "The report, destination or permission changed. Preview again."
        )
    return as_json(client.submit_report({**body, "confirmed": ask}))


def run_shared(args: argparse.Namespace, client: StudioClient) -> int:
    """Dispatch context, inbox, product reports and media commands."""
    if args.cmd == "reports":
        emit(_list_reports(args, client))
    elif args.cmd == "report":
        emit(_report(args, client))
    elif args.cmd == "context":
        emit(_context(client, args.project))
    elif args.cmd == "inbox":
        return _cmd_inbox(args, client)
    elif args.cmd != "media":
        raise ValueError(f"Unknown command {args.cmd!r}.")
    elif args.media_cmd == "upload":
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
