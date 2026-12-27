"""OpenDLE Studio command line."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from typing import Any

from studio_sdk import StudioClient, StudioError, commands, feedback
from studio_sdk.client import as_json, make_cost, revision_key
from studio_sdk.install import install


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


def run(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="studio", description="Work with an OpenDLE Studio workspace."
    )
    parser.add_argument(
        "--version", action="version", version=version("opendle-studio-sdk")
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("whoami", help="Check the active workspace and token capabilities.")
    sub.add_parser("projects", help="List the first page of projects.")
    sub.add_parser("gpu", help="Show GPU queue and worker status.")
    sub.add_parser(
        "compute",
        help="Inspect paired machines, compute policy and recent private jobs.",
    )
    p, _ = commands.add_parsers(sub)
    p.add_argument(
        "--recipe",
        type=Path,
        help="JSON object to include as written. Referenced files are never uploaded implicitly.",
    )
    skills = sub.add_parser("skills", help="Install operational skills for your agent.")
    skills.add_argument("action", choices=("install",))
    skills.add_argument("--project", type=Path, default=Path.cwd())
    feedback.add_parser(sub)
    args = parser.parse_args(argv)
    try:
        if args.cmd == "skills":
            commands.emit({"installed": install(args.project)})
            return 0
        if args.cmd == "feedback":
            commands.emit(feedback.report(args))
            return 0
        with StudioClient.from_env() as client:
            if args.cmd == "whoami":
                commands.emit(asdict(client.identity()))
            elif args.cmd == "projects":
                commands.emit(client.list_projects())
            elif args.cmd == "gpu":
                commands.emit(as_json(client.read_gpu_status()))
            elif args.cmd == "compute":
                commands.emit(client.read_compute())
            elif args.cmd == "submit":
                commands.emit(submit(args, client))
            else:
                return commands.run_shared(args, client)
    except (
        TypeError,
        ValueError,
        OSError,
        StudioError,
        subprocess.TimeoutExpired,
    ) as exc:
        print(f"studio: {exc}", file=sys.stderr)
        return 1
    return 0


def main() -> None:
    raise SystemExit(run())
