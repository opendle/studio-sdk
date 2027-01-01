"""The `scenes` command of Scenes.run."""

from __future__ import annotations

import argparse
import json
import re
import sys
from mimetypes import guess_type
from pathlib import Path
from typing import TYPE_CHECKING, Any

from scenes_sdk.console import emit

if TYPE_CHECKING:
    from scenes_sdk.client import ScenesClient

# The highest number of frames in one request to the queue.
MAX_FRAMES = 100


def submit(args: argparse.Namespace, client: ScenesClient) -> dict[str, Any]:
    from scenes_sdk import commands
    from scenes_sdk.client import as_json, make_cost, revision_key

    commands.validate_submission(args)
    files = commands.role_files(args.file)
    recipe = json.loads(args.recipe.read_text("utf-8")) if args.recipe else {}
    if not isinstance(recipe, dict):
        raise TypeError("Expected a JSON object in --recipe.")
    for name in ("provider", "model"):
        if value := getattr(args, name):
            recipe[name] = value
    text = None
    if args.text:
        text = (
            sys.stdin.read() if args.text == "-" else Path(args.text).read_text("utf-8")
        )
    shot = client.resolve_shot_id(args.project, args.shot) if args.shot else None
    cost = make_cost(
        usd=args.cost,
        credits=args.credits,
        basis=args.cost_basis,
        credit_unit=args.credit_unit,
        provider=args.provider or "",
        model=args.model or "",
    )
    request = commands.submission(
        args,
        client,
        shot_id=shot,
        text=text,
        recipe=recipe,
        cost=cost,
        attached=client.revision_files(files, stage=args.stage),
    )
    request.idempotency_key = revision_key(args.project, request)
    return as_json(client.create_revision(args.project, request).revision)


def compute_submit(
    path: Path, frames: str | None, client: ScenesClient
) -> dict[str, Any]:
    """Queue one file on private workers. Refuse a bad request before the upload."""
    if not path.is_file():
        raise ValueError(f"{path}: no such file.")
    job: dict[str, Any]
    if path.suffix.lower() == ".blend":
        match = re.fullmatch(r"(\d+)(?:-(\d+))?", frames or "1")
        first, last = (int(match[1]), int(match[2] or match[1])) if match else (0, 0)
        if not 1 <= first <= last < first + MAX_FRAMES:
            raise ValueError(
                f"--frames needs N or N-M, with 1 to {MAX_FRAMES} frames; got {frames!r}."
            )
        job = {"kind": "blender", "frame": first, "end_frame": last}
    elif (guess_type(path.name)[0] or "").startswith("video/"):
        if frames is not None:
            raise ValueError("--frames applies only to a .blend file.")
        job = {"kind": "transcode"}
    else:
        raise ValueError(
            f"{path.name}: private workers take only a .blend file or a video."
        )
    if client.read_compute()["preference"] == "cloud":
        raise ValueError(
            "This workspace runs jobs only in the cloud. An admin can change "
            "Where jobs run in Settings > Private workers."
        )
    job["media_id"] = client.upload_media_id(
        path, media_role="general" if job["kind"] == "blender" else "video"
    )
    return {"media_id": job["media_id"], **client.queue_compute_job(job)}


def _parser() -> argparse.ArgumentParser:
    from scenes_sdk import commands, console, generate, websites
    from scenes_sdk.workspace_export import add_export_parser

    parser, sub = console.parser()
    sub.add_parser("projects", help="List the first page of projects.")
    sub.add_parser("gpu", help="Show the generation queue and its servers.")
    p = sub.add_parser(
        "compute", help="Show the private workers and their jobs, or submit jobs."
    )
    compute = p.add_subparsers(dest="compute_cmd")
    p = compute.add_parser(
        "submit",
        help="Render a .blend file or convert a video on private workers.",
        description="Upload a file and queue it on private workers. A packed .blend "
        "file renders with Cycles to one PNG for each frame. A video converts to an "
        "H.264 MP4. This never rents a server.",
    )
    p.add_argument("file", type=Path, metavar="FILE")
    p.add_argument(
        "--frames",
        metavar="N[-M]",
        help="Blender frames, both included, up to 100. Default: 1.",
    )
    p = compute.add_parser("jobs", help="Show jobs by ID, also old ones.")
    p.add_argument("job_id", nargs="+", metavar="JOB_ID", help="Up to 100 IDs.")
    generate.add_parser(sub)
    websites.add_parser(sub)
    add_export_parser(sub)
    p, _ = commands.add_parsers(sub)
    p.add_argument(
        "--recipe",
        type=Path,
        help="JSON object to include as written. Referenced files are never uploaded implicitly.",
    )
    return parser


def _command(args: argparse.Namespace, client: ScenesClient) -> int:
    """Run a command that only Scenes.run has."""
    if args.cmd == "projects":
        emit(client.list_projects())
    elif args.cmd == "gpu":
        from scenes_sdk.client import as_json

        emit(as_json(client.read_gpu_status()))
    elif args.cmd == "compute":
        if args.compute_cmd == "submit":
            emit(compute_submit(args.file, args.frames, client))
        elif args.compute_cmd == "jobs":
            emit(client.read_compute(job_id=args.job_id)["jobs"])
        else:
            emit(client.read_compute())
    elif args.cmd == "generate":
        from scenes_sdk import generate

        answer, code = generate.run(args, client)
        emit(answer)
        return code
    elif args.cmd == "website":
        from scenes_sdk import websites

        found = websites.run(args, client)
        if isinstance(found, str):
            print(found)
        else:
            emit(found)
    elif args.cmd == "export":
        from scenes_sdk import export_workspace

        summary, code = export_workspace.run(args, client)
        emit(summary)
        return code
    elif args.cmd == "submit":
        emit(submit(args, client))
    else:
        from scenes_sdk import commands

        return commands.run_shared(args, client)
    return 0


def _client_type() -> type[ScenesClient]:
    from scenes_sdk.client import ScenesClient

    return ScenesClient


def run(argv: list[str] | None = None) -> int:
    """Run one command and return its exit code."""
    from scenes_sdk import console

    return console.run(_parser(), argv, _client_type, _command)


def main() -> None:
    """Run the command, then keep the installation up to date."""
    if sys.argv[1:] == ["--version"]:
        from scenes_sdk.product import PRODUCT

        print(PRODUCT.version)
        return
    from scenes_sdk import console

    console.main(run)
