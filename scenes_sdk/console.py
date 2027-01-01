# Generated from the shared SDK runtime. Do not edit this copy.
"""The commands that each SDK has. An SDK adds its own to the same parser."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

from .product import PRODUCT

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from .transport import Transport


def emit(data: object) -> None:
    """Print one JSON value."""
    print(json.dumps(data, indent=2, ensure_ascii=False, default=str))


def parser() -> tuple[argparse.ArgumentParser, Any]:
    """Return the parser with the shared commands, and its list of commands."""
    from . import feedback, reports

    root = argparse.ArgumentParser(
        prog=PRODUCT.command,
        description=f"Work with {PRODUCT.name}. "
        f"Documentation: {PRODUCT.site_url}/llms.txt",
    )
    root.add_argument("--version", action="version", version=PRODUCT.version)
    sub = root.add_subparsers(dest="cmd", required=True)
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
    p = sub.add_parser(
        "api",
        help="Send a request to any API route.",
        description=f"Routes: {PRODUCT.site_url}/docs/api-reference.md",
    )
    p.add_argument("method", choices=("get", "post", "patch", "put", "delete"))
    p.add_argument("path", help="The route, with or without /api/v1, and its query.")
    p.add_argument("--data", metavar="JSON", help="Request body, or - for stdin.")
    p = sub.add_parser("skills", help="Install only the agent skills.")
    p.add_argument("action", choices=("install",))
    p.add_argument("--project", type=Path, default=Path.cwd())
    reports.add_parsers(sub)
    feedback.add_parser(sub)
    return root, sub


def _resolve_client_type[C: Transport](
    client_type: type[C] | Callable[[], type[C]],
) -> type[C]:
    return client_type if isinstance(client_type, type) else client_type()


def _login(args: argparse.Namespace, client_type: type[Transport]) -> dict[str, Any]:
    from . import auth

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
                f"{PRODUCT.command} login --finish 'ADDRESS'",
            }
    with client_type(origin, auth.StoredLogin(origin)) as client:
        return {"signed_in": True, "origin": origin, **client.whoami()}


def doctor(client_type: type[Transport]) -> tuple[dict[str, Any], bool]:
    """Check the parts of the setup. Each problem has its command."""
    from . import auth, update
    from .install import find_folder, is_current
    from .transport import ApiError

    todo: list[str] = []
    folder = find_folder(Path.cwd())
    if folder is None:
        todo.append(f"Run `{PRODUCT.command} setup FOLDER`, then work in that folder.")
    elif not is_current(folder):
        todo.append(f"Run `{PRODUCT.command} setup '{folder}'` to update the skills.")
    access: dict[str, Any] | None = None
    try:
        with client_type.from_env() as client:
            access = {"origin": client.api_url, **client.whoami()}
    except auth.LoginError as exc:
        todo.append(str(exc))
    except (ApiError, OSError) as exc:
        todo.append(f"{PRODUCT.name} did not answer: {exc}")
    if not update.managed():
        todo.append(
            "For automatic updates, run: "
            f"uv tool install --force '{PRODUCT.install_source}'"
        )
    result = {
        "version": PRODUCT.version,
        "folder": str(folder) if folder else None,
        "access": access,
        "todo": todo,
        "check_in_your_client": PRODUCT.client_check,
    }
    return result, not todo


def _local(
    args: argparse.Namespace,
    client_type: type[Transport] | Callable[[], type[Transport]],
) -> int | None:
    """Run a command that needs no access. Return None for the other commands."""
    healthy = True
    match args.cmd:
        case "setup":
            from .install import setup

            emit(setup(args.folder))
        case "skills":
            from .install import install

            emit(install(args.project)._asdict())
        case "feedback":
            from . import feedback

            emit(feedback.report(args))
        case "login":
            emit(_login(args, _resolve_client_type(client_type)))
        case "logout":
            from . import auth

            emit({"signed_out": auth.logout(auth.api_origin())})
        case "update":
            from . import update

            emit(update.update())
        case "doctor":
            result, healthy = doctor(_resolve_client_type(client_type))
            emit(result)
        case _:
            return None
    return 0 if healthy else 1


def _api(args: argparse.Namespace, client: Transport) -> object:
    """Send one request to a route of the public API reference."""
    data = None
    if args.data is not None:
        data = json.loads(sys.stdin.read() if args.data == "-" else args.data)
    answer = client.request(args.method, args.path, data)
    return {"ok": True} if answer is None else answer


def _remote[C: Transport](
    args: argparse.Namespace,
    client: C,
    command: Callable[[argparse.Namespace, C], int],
) -> int:
    match args.cmd:
        case "whoami":
            emit(client.whoami())
        case "api":
            emit(_api(args, client))
        case "reports":
            from . import reports

            emit(reports.list_reports(args, client))
        case "report":
            from . import reports

            emit(reports.report(args, client))
        case _:
            return command(args, client)
    return 0


def run[C: Transport](
    root: argparse.ArgumentParser,
    argv: Sequence[str] | None,
    client_type: type[C] | Callable[[], type[C]],
    command: Callable[[argparse.Namespace, C], int],
) -> int:
    """Run one command and return its exit code. COMMAND runs those of the SDK."""
    args = root.parse_args(argv)
    try:
        code = _local(args, client_type)
        if code is None:
            resolved = _resolve_client_type(client_type)
            with resolved.from_env() as client:
                code = _remote(args, client, command)
    except (
        TypeError,
        ValueError,
        OSError,
        subprocess.TimeoutExpired,
    ) as exc:
        print(f"{PRODUCT.command}: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        from .transport import ApiError

        if isinstance(exc, ApiError):
            print(f"{PRODUCT.command}: {exc}", file=sys.stderr)
            return 1
        httpx_mod = sys.modules.get("httpx")
        if httpx_mod is not None and isinstance(exc, httpx_mod.HTTPError):
            print(f"{PRODUCT.command}: {exc}", file=sys.stderr)
            return 1
        raise
    return code


def main(command: Callable[[], int]) -> None:
    """Run the command, then keep the installation up to date."""
    code = command()
    sys.stdout.flush()
    if sys.argv[1:2] != ["update"]:
        from . import update

        update.after_command()
    raise SystemExit(code)
