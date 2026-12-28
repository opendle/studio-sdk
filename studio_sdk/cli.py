"""The `studio` command of Scenes.run."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import asdict
from importlib.metadata import version
from mimetypes import guess_type
from pathlib import Path
from typing import Any

import httpx

from studio_sdk import (
    StudioClient,
    StudioError,
    auth,
    commands,
    feedback,
    generate,
    update,
)
from studio_sdk.client import as_json, make_cost, revision_key
from studio_sdk.install import find_folder, install, is_current, setup

# The highest number of frames in one request to the queue.
MAX_FRAMES = 100


def submit(args: argparse.Namespace, client: StudioClient) -> dict[str, Any]:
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
    path: Path, frames: str | None, client: StudioClient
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


def _login(args: argparse.Namespace) -> dict[str, Any]:
    if args.finish:
        origin = auth.finish(args.finish)
    else:
        origin = auth.api_origin()
        link = auth.login(origin, remote=args.remote)
        if link is not None:
            return {
                "signed_in": False,
                "open": link,
                "next": "Ask the user to open the link and approve. Their browser then "
                "shows a page at 127.0.0.1 that does not load. Ask for the complete "
                "address of that page within 5 minutes and run: "
                "studio login --finish 'ADDRESS'",
            }
    with StudioClient(origin, auth.StoredLogin(origin)) as client:
        return {"signed_in": True, "origin": origin, **asdict(client.identity())}


def _api(args: argparse.Namespace, client: StudioClient) -> Any:
    """Send one request to a route of the public API reference."""
    path = "/" + args.path.lstrip("/")
    if not path.startswith("/api/v1/"):
        path = "/api/v1" + path
    body = None
    if args.data is not None:
        body = json.loads(sys.stdin.read() if args.data == "-" else args.data)
    method = args.method.upper()
    path, _, query = path.partition("?")
    response = client._send(
        method,
        path,
        retry=method == "GET",
        params=httpx.QueryParams(query) if query else None,
        json_body=body,
    )
    return response.json() if response.content else {"ok": True}


def doctor() -> tuple[dict[str, Any], bool]:
    """Check the parts of the setup. Each problem has its command."""
    todo = []
    folder = find_folder(Path.cwd())
    if folder is None:
        todo.append("Run `studio setup FOLDER`, then work in that folder.")
    elif not is_current(folder):
        todo.append(f"Run `studio setup '{folder}'` to update the skills.")
    access: dict[str, Any] | None = None
    try:
        with StudioClient.from_env() as client:
            access = {"origin": client.api_url, **asdict(client.identity())}
    except auth.LoginError as exc:
        todo.append(str(exc))
    except (StudioError, OSError) as exc:
        todo.append(f"Scenes.run did not answer: {exc}")
    if not update.managed():
        todo.append(
            f"For automatic updates, run: uv tool install --force '{update.SOURCE}'"
        )
    result = {
        "version": version(update.PACKAGE),
        "folder": str(folder) if folder else None,
        "access": access,
        "todo": todo,
        "check_in_your_client": "The MCP server `studio` is connected and "
        "`studio_read_me` names the same workspace.",
    }
    return result, not todo


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="studio",
        description="Work with Scenes.run. Documentation: https://scenes.run/llms.txt",
    )
    parser.add_argument("--version", action="version", version=version(update.PACKAGE))
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("setup", help="Make or repair a working folder for an agent.")
    p.add_argument("folder", type=Path, nargs="?", default=Path())
    p = sub.add_parser("login", help="Sign in with the browser.")
    p.add_argument(
        "--remote",
        action="store_true",
        help="The browser is on another computer: print the link and stop.",
    )
    p.add_argument(
        "--finish", metavar="ADDRESS", help="Use the address that the browser shows."
    )
    sub.add_parser("logout", help="End the sign-in of this computer.")
    sub.add_parser("doctor", help="Check the setup and say what is missing.")
    sub.add_parser("update", help="Install the newest version now.")
    sub.add_parser("whoami", help="Show the workspace and what you can do in it.")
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
    p = sub.add_parser(
        "api",
        help="Send a request to any API route.",
        description="Routes: https://scenes.run/docs/api-reference.md",
    )
    p.add_argument("method", choices=("get", "post", "patch", "put", "delete"))
    p.add_argument("path", help="For example /projects?limit=5")
    p.add_argument("--data", metavar="JSON", help="Request body, or - for stdin.")
    p, _ = commands.add_parsers(sub)
    p.add_argument(
        "--recipe",
        type=Path,
        help="JSON object to include as written. Referenced files are never uploaded implicitly.",
    )
    skills = sub.add_parser("skills", help="Install only the agent skills.")
    skills.add_argument("action", choices=("install",))
    skills.add_argument("--project", type=Path, default=Path.cwd())
    feedback.add_parser(sub)
    return parser


def _local(args: argparse.Namespace) -> int | None:
    """Run a command that needs no access. Return None for the other commands."""
    if args.cmd == "setup":
        commands.emit(setup(args.folder))
    elif args.cmd == "skills":
        commands.emit(install(args.project)._asdict())
    elif args.cmd == "feedback":
        commands.emit(feedback.report(args))
    elif args.cmd == "login":
        commands.emit(_login(args))
    elif args.cmd == "logout":
        commands.emit({"signed_out": auth.logout(auth.api_origin())})
    elif args.cmd == "update":
        commands.emit(update.update())
    elif args.cmd == "doctor":
        result, healthy = doctor()
        commands.emit(result)
        return 0 if healthy else 1
    else:
        return None
    return 0


def _remote(args: argparse.Namespace, client: StudioClient) -> int:
    if args.cmd == "whoami":
        commands.emit(asdict(client.identity()))
    elif args.cmd == "projects":
        commands.emit(client.list_projects())
    elif args.cmd == "gpu":
        commands.emit(as_json(client.read_gpu_status()))
    elif args.cmd == "compute":
        if args.compute_cmd == "submit":
            commands.emit(compute_submit(args.file, args.frames, client))
        elif args.compute_cmd == "jobs":
            commands.emit(client.read_compute(job_id=args.job_id)["jobs"])
        else:
            commands.emit(client.read_compute())
    elif args.cmd == "generate":
        answer, code = generate.run(args, client)
        commands.emit(answer)
        return code
    elif args.cmd == "api":
        commands.emit(_api(args, client))
    elif args.cmd == "submit":
        commands.emit(submit(args, client))
    else:
        return commands.run_shared(args, client)
    return 0


def run(argv: list[str] | None = None) -> int:
    """Run one command and return its exit code."""
    args = _parser().parse_args(argv)
    try:
        code = _local(args)
        if code is None:
            with StudioClient.from_env() as client:
                code = _remote(args, client)
    except (
        TypeError,
        ValueError,
        OSError,
        StudioError,
        httpx.HTTPError,
        subprocess.TimeoutExpired,
    ) as exc:
        print(f"studio: {exc}", file=sys.stderr)
        return 1
    return code


def main() -> None:
    """Run the command, then keep the installation up to date."""
    code = run()
    sys.stdout.flush()
    if sys.argv[1:2] != ["update"]:
        update.after_command()
    raise SystemExit(code)
