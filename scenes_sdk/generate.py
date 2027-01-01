"""Queue images, videos, 3D renders and web animations from local files.

Each function builds one `scenes.generation-task/v1` package and adds it to the
generation queue. Scenes.run checks the package: this module holds no limits.
Nothing here rents a server or approves spending.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import re
import sys
import zipfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from typing import TYPE_CHECKING, Any, TypedDict, Unpack

from scenes_sdk._constants import (
    AUDIO_SUFFIXES,
    IMAGE_SUFFIXES,
    VIDEO_SUFFIXES,
    MediaRole,
)

if TYPE_CHECKING:
    from scenes_sdk.client import ScenesClient
    from scenes_sdk.models import EnqueueResponse, GpuTaskOut

ENDED = frozenset({"completed", "failed", "cancelled", "unconfirmed"})
_QUEUE = "/api/v1/gpu/queue"
_POLL_S = 5.0


def __getattr__(name: str) -> Any:
    if name in ("EnqueueResponse", "GpuTaskOut"):
        from scenes_sdk import models

        value = getattr(models, name)
        globals()[name] = value
        return value
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)


class Options(TypedDict, total=False):
    """The options of every function here."""

    label: str
    # Keep the task paused until someone resumes it.
    paused: bool
    # Another key queues a package again that is already in the queue or done.
    key: str
    # Build the request, but upload and queue nothing.
    dry_run: bool


@dataclass(frozen=True, slots=True)
class Submission:
    """One request to the queue and its answer.

    After a dry run, `task` is None. A file in `missing` is not in Scenes.run, so
    its `media_id` and the package hash of the request are None.
    """

    request: dict[str, Any]
    missing: tuple[Path, ...] = ()
    task: GpuTaskOut | None = None
    created: bool = False


def _digest(document: Any) -> str:
    text = json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )
    return hashlib.sha256(text.encode()).hexdigest()


def package_sha256(payload: Mapping[str, Any]) -> str:
    """Return the hash of a package: all fields but the hash itself and the review."""
    skip = ("package_sha256", "review")
    return _digest({key: value for key, value in payload.items() if key not in skip})


def zip_folder(folder: Path, target: Path) -> Path:
    """Write a web animation folder to TARGET. The same files give the same bytes.

    Hidden files stay out. A symbolic link is an error.
    """
    if not (folder / "index.html").is_file():
        raise ValueError(f"{folder} has no index.html.")
    found = {}
    for root, folders, names in os.walk(folder):
        folders[:] = [name for name in folders if not name.startswith(".")]
        for name in (*folders, *names):
            path = Path(root, name)
            if name.startswith("."):
                continue
            if path.is_symlink():
                raise ValueError(f"{path} is a symbolic link. Replace it with a file.")
            if path.is_file():
                found[path.relative_to(folder).as_posix()] = path
    with zipfile.ZipFile(target, "w") as archive:
        for name, path in sorted(found.items()):
            # Fixed time and mode. Stored, because zlib versions compress differently.
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            entry.file_size = path.stat().st_size
            with path.open("rb") as source, archive.open(entry, "w") as out:
                while block := source.read(1 << 20):
                    out.write(block)
    return target


def _media_role(path: Path) -> MediaRole:
    suffix = path.suffix.lower()
    if suffix in IMAGE_SUFFIXES:
        return "image"
    if suffix in VIDEO_SUFFIXES:
        return "video"
    return "audio" if suffix in AUDIO_SUFFIXES else "general"


@dataclass(slots=True)
class _Inputs:
    """The `files` of a package. Each different file is there once."""

    client: ScenesClient
    dry_run: bool
    files: dict[str, dict[str, Any]] = field(default_factory=dict)
    missing: list[Path] = field(default_factory=list)
    names: dict[str, str] = field(default_factory=dict)

    def add(self, path: Path, role: str, name: str | None = None) -> str:
        """Upload PATH, or reuse the copy in Scenes.run. Return its package name."""
        from scenes_sdk.transfer import sha256_file

        if not path.is_file():
            raise ValueError(f"{path}: no such file.")
        digest = sha256_file(path)
        if digest in self.names:
            return self.names[digest]
        media_id = None
        media_role = _media_role(path)
        if not self.dry_run:
            media_id = self.client.upload_media_id(path, media_role=media_role)
        else:
            for row in self.client.find_media(sha256=digest).items:
                if row.media_role == media_role:
                    media_id = row.id
                    break
            else:
                self.missing.append(path)
        if name is None:
            count = 1 + sum(entry["role"] == role for entry in self.files.values())
            name = f"{role}-{count}{path.suffix.lower()}"
        self.files[name] = {
            "role": role,
            "media_id": media_id,
            "sha256": digest,
            "bytes": path.stat().st_size,
        }
        self.names[digest] = name
        return name


def _overlap(shot: Mapping[str, Any], seconds: float | None) -> dict[str, Any]:
    """Return the edit times that Scenes.run compares for a shot with an overlap."""
    if not (shot.get("overlap_start_s") or shot.get("overlap_end_s")):
        return {}
    keys = ("start_s", "end_s", "overlap_start_s", "overlap_end_s")
    window = {key: shot[key] for key in keys}
    start = round(window["start_s"] - window["overlap_start_s"], 6)
    end = window["end_s"] + window["overlap_end_s"]
    if seconds is not None:
        end = start + seconds
    return {
        "generation_window": window,
        "clock": {"start": start, "end": round(end, 6)},
    }


def _find_shot(rows: Sequence[Mapping[str, Any]], shot: str) -> Mapping[str, Any]:
    for row in rows:
        if shot == row["id"] or shot.lower() == str(row["code"]).lower():
            return row
    raise ValueError(f"No shot {shot!r} in this project.")


def _submit(
    client: ScenesClient,
    project: str,
    shot: str | None,
    build: Callable[[_Inputs], dict[str, Any]],
    *,
    label: str,
    seconds: float | None = None,
    review: Mapping[str, Any] | None = None,
    draft: bool = False,
    options: Options,
) -> Submission:
    """Build the package that BUILD describes, and add it to the queue."""
    detail = client.project_detail(project, "shots")
    row = _find_shot(detail["shots"], shot) if shot else None
    dry_run = options.get("dry_run", False)
    inputs = _Inputs(client, dry_run)
    payload: dict[str, Any] = {
        "schema": "scenes.generation-task/v1",
        **build(inputs),
        "files": inputs.files,
        **(_overlap(row, seconds) if row else {}),
    }
    digest = None if inputs.missing else package_sha256(payload)
    payload["package_sha256"] = digest
    if review is not None:
        # A review of another package keeps its own hash, so Scenes.run refuses it.
        payload["review"] = {"package_sha256": digest, **review}
    request: dict[str, Any] = {
        "project_id": detail["project"]["id"],
        "shot_id": row["id"] if row else None,
        "label": options.get("label") or label,
        "payload": payload,
    }
    if draft:
        request["draft"] = True
    if options.get("paused"):
        request["initial_state"] = "paused"
    if key := options.get("key"):
        request["idempotency_key"] = key
    elif digest:
        target = [request["project_id"], request["shot_id"], draft, digest]
        request["idempotency_key"] = "generate/" + _digest(target)
    if dry_run:
        return Submission(request, tuple(inputs.missing))
    from scenes_sdk._base import ScenesError

    try:
        # Send it as it is: only the server decides what it takes.
        answer = client._send("POST", _QUEUE, retry=True, json_body=request)
    except ScenesError as exc:
        if exc.status_code != 409 or "idempotency_key" not in exc.detail:
            raise
        raise ScenesError(
            exc.method,
            exc.path,
            exc.status_code,
            "This package was queued before with other options. "
            "Use another key to queue it again.",
        ) from exc
    enqueue_model: type[EnqueueResponse] = sys.modules[__name__].EnqueueResponse
    result = enqueue_model.model_validate(answer.json())
    return Submission(request, task=result.task, created=result.created)


def image(
    client: ScenesClient,
    project: str,
    *,
    prompt: str,
    width: int,
    height: int,
    shot: str | None = None,
    model: str = "z-image-turbo",
    seed: int | None = None,
    references: Sequence[Path] = (),
    destination: str | None = None,
    asset_id: str | None = None,
    asset_item_id: str | None = None,
    **options: Unpack[Options],
) -> Submission:
    """Make a picture for a shot, or for the asset ASSET_ID. The seed is random."""
    section: dict[str, Any] = {
        "width": width,
        "height": height,
        "seed": random.randrange(2**32) if seed is None else seed,
        "destination": destination or ("asset" if asset_id else "start_frame"),
    }
    if asset_id:
        section["asset_id"] = asset_id
    if asset_item_id:
        section["asset_item_id"] = asset_item_id

    def build(inputs: _Inputs) -> dict[str, Any]:
        if references:
            names = [inputs.add(path, "reference") for path in references]
            section["references"] = names
        return {"backend": "image", "model": model, "prompt": prompt, "image": section}

    label = "Image" if asset_id else str(section["destination"]).replace("_", " ")
    return _submit(
        client, project, shot, build, label=label.capitalize(), options=options
    )


def video(
    client: ScenesClient,
    project: str,
    *,
    shot: str,
    prompt: str,
    model: str = "minimax-h3",
    audio: Path | None = None,
    start_frame: Path | None = None,
    end_frame: Path | None = None,
    references: Sequence[Path] = (),
    seconds: float | None = None,
    preset: str | None = None,
    seed: int | None = None,
    draft: bool = False,
    review: Mapping[str, Any] | None = None,
    override: str | None = None,
    **options: Unpack[Options],
) -> Submission:
    """Make a take with MiniMax H3.

    REFERENCES are `<Picture N>` and `<Video N>` of the prompt, in order. REVIEW is
    the independent review of this package. OVERRIDE is the reason to have none.
    """
    if review is not None and override is not None:
        raise ValueError("Give a review or the reason to have none, not both.")
    if override is not None:
        now = datetime.now(UTC).isoformat(timespec="seconds")
        review = {"override": override, "at": now}

    def build(inputs: _Inputs) -> dict[str, Any]:
        section: dict[str, Any] = {"prompt": prompt}
        single = {"start_frame": start_frame, "end_frame": end_frame, "audio": audio}
        for role, path in single.items():
            if path is not None:
                section[role] = inputs.add(path, role, role + path.suffix.lower())
        for path in references:
            is_video = _media_role(path) == "video"
            name = inputs.add(path, "ref_video" if is_video else "reference")
            section.setdefault("ref_videos" if is_video else "references", []).append(
                name
            )
        given = {"seconds": seconds, "preset": preset, "seed": seed}
        section.update({k: v for k, v in given.items() if v is not None})
        return {"backend": "h3", "model": model, "prompt": prompt, "h3": section}

    return _submit(
        client,
        project,
        shot,
        build,
        label="Take",
        seconds=seconds,
        review=review,
        draft=draft,
        options=options,
    )


def render(
    client: ScenesClient,
    project: str,
    scene: Path,
    *,
    shot: str,
    start: int,
    end: int,
    fps: int,
    mode: str = "private",
    **options: Unpack[Options],
) -> Submission:
    """Render frames START to END of a packed .blend file to a take."""

    def build(inputs: _Inputs) -> dict[str, Any]:
        inputs.add(scene, "scene", "scene.blend")
        return {
            "backend": "blender",
            "model": "blender-cycles",
            "prompt": scene.stem,
            "render": {"mode": mode, "start": start, "end": end, "fps": fps},
        }

    return _submit(
        client,
        project,
        shot,
        build,
        label="3D render",
        seconds=(end - start + 1) / fps if fps else None,
        options=options,
    )


def browser(
    client: ScenesClient,
    project: str,
    page: Path,
    *,
    shot: str,
    width: int,
    height: int,
    start: int,
    end: int,
    fps: float,
    transparent: bool = False,
    **options: Unpack[Options],
) -> Submission:
    """Render frames START to END of a web animation (a folder or a zip) to a take."""
    section = {
        "width": width,
        "height": height,
        "fps": fps,
        "start": start,
        "end": end,
    }
    if transparent:
        section["transparent"] = True
    with TemporaryDirectory() as folder:

        def build(inputs: _Inputs) -> dict[str, Any]:
            is_folder = page.is_dir()
            bundle = zip_folder(page, Path(folder, "bundle.zip")) if is_folder else page
            inputs.add(bundle, "bundle", "bundle.zip")
            return {
                "backend": "browser",
                "model": "chromium",
                "prompt": page.resolve().stem,
                "browser": section,
            }

        result = _submit(
            client,
            project,
            shot,
            build,
            label="Web animation",
            seconds=(end - start + 1) / fps if fps else None,
            options=options,
        )
    # The zip is gone. Name what the caller gave.
    if result.missing:
        return Submission(result.request, missing=(page,))
    return result


def wait(
    client: ScenesClient,
    task_id: str,
    *,
    timeout_s: float | None = None,
    on_change: Callable[[GpuTaskOut], None] | None = None,
) -> GpuTaskOut:
    """Follow a task until its state is in `ENDED` or until the time is over."""
    from scenes_sdk._base import RETRY_STATUS, ScenesError

    deadline = math.inf if timeout_s is None else monotonic() + timeout_s
    last: object = None
    while True:
        try:
            task = client.read_gpu_task(task_id).task
        except ScenesError as exc:
            # The client already tried again. A task can take hours, so go on.
            if (
                exc.status_code not in {0, *RETRY_STATUS}
                or monotonic() + _POLL_S >= deadline
            ):
                raise
            client._sleep(_POLL_S)
            continue
        now = (task.state, task.progress, task.frames_done)
        if on_change and now != last:
            on_change(task)
        last = now
        left = deadline - monotonic()
        if task.state in ENDED or left <= 0:
            return task
        client._sleep(min(_POLL_S, left))


# -- command -----------------------------------------------------------------------


def _pair(pattern: str, text: str, form: str) -> tuple[int, int]:
    match = re.fullmatch(pattern, text)
    if match is None:
        raise argparse.ArgumentTypeError(f"needs {form}, got {text!r}")
    return int(match[1]), int(match[2] or match[1])


def _size(text: str) -> tuple[int, int]:
    return _pair(r"(\d+)x(\d+)", text, "WIDTHxHEIGHT")


def _frames(text: str) -> tuple[int, int]:
    return _pair(r"(\d+)(?:-(\d+))?", text, "N or N-M")


def _fps(text: str) -> int | float:
    try:
        value = float(text)
    except ValueError:
        value = 0.0
    if not (math.isfinite(value) and value > 0):
        raise argparse.ArgumentTypeError(f"needs a positive number, got {text!r}")
    return int(value) if value.is_integer() else value


def _add_prompt(p: argparse.ArgumentParser) -> None:
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--prompt", metavar="TEXT")
    group.add_argument("--prompt-file", metavar="FILE", help="Or - for stdin.")


def add_parser(sub: Any) -> None:
    """Register `scenes generate`."""
    kinds = sub.add_parser(
        "generate",
        help="Queue an image, a video, a 3D render or a web animation.",
        description="Upload the files, build the task package and queue it. This never "
        "rents a server or approves spending.",
    ).add_subparsers(dest="generate_cmd", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--project", required=True, help="Project ID or slug.")
    common.add_argument("--label", help="Name of the version in review.")
    common.add_argument(
        "--key", metavar="NAME", help="Queue the same package again under this key."
    )
    common.add_argument(
        "--timeout", type=float, metavar="SECONDS", help="End --wait after this time."
    )
    mode = common.add_mutually_exclusive_group()
    mode.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the request. Upload and queue nothing.",
    )
    mode.add_argument(
        "--paused", action="store_true", help="Queue the task, but do not start it."
    )
    mode.add_argument(
        "--wait",
        action="store_true",
        help="Follow the task to its end. Exit code: 0 completed, 1 not completed, "
        "3 timeout.",
    )
    shot = argparse.ArgumentParser(add_help=False)
    shot.add_argument("--shot", required=True, help="Shot ID or shot code (S04).")

    p = kinds.add_parser(
        "image",
        parents=[common],
        help="Make a picture for a shot or an asset on private workers.",
    )
    _add_prompt(p)
    p.add_argument("--shot", help="Shot ID or shot code (S04).")
    p.add_argument("--model", default="z-image-turbo", help="Default: %(default)s.")
    p.add_argument("--size", type=_size, required=True, metavar="WIDTHxHEIGHT")
    p.add_argument("--seed", type=int, help="Default: random.")
    p.add_argument(
        "--reference",
        type=Path,
        action="append",
        default=[],
        metavar="FILE",
        help="A picture, for a model that takes pictures (repeat).",
    )
    p.add_argument(
        "--destination",
        help="start_frame (default), keyframe, or asset (default with --asset).",
    )
    p.add_argument("--asset", metavar="ID", help="Add the picture to this asset.")
    p.add_argument(
        "--asset-item", metavar="ID", help="The asset picture that it replaces."
    )

    p = kinds.add_parser(
        "video", parents=[common, shot], help="Make a take with MiniMax H3."
    )
    _add_prompt(p)
    p.add_argument("--model", default="minimax-h3", help="Default: %(default)s.")
    p.add_argument("--audio", type=Path, metavar="FILE", help="The soundtrack.")
    p.add_argument("--start-frame", type=Path, metavar="FILE")
    p.add_argument("--end-frame", type=Path, metavar="FILE")
    p.add_argument(
        "--reference",
        type=Path,
        action="append",
        default=[],
        metavar="FILE",
        help="<Picture N> or <Video N> of the prompt, in order (repeat).",
    )
    p.add_argument("--seconds", type=float, help="Length. Match the soundtrack.")
    p.add_argument("--preset", help="For example 864p. Default: of the project.")
    p.add_argument("--seed", type=int)
    p.add_argument("--draft", action="store_true", help="Make a cheap draft first.")
    review = p.add_mutually_exclusive_group()
    review.add_argument(
        "--review",
        type=Path,
        metavar="FILE",
        help="JSON review of this package: reviewer, verdict, package_sha256, at, notes.",
    )
    review.add_argument(
        "--override", metavar="REASON", help="Why the package has no review."
    )

    p = kinds.add_parser(
        "render",
        parents=[common, shot],
        help="Render a packed .blend file to a take with Cycles.",
    )
    p.add_argument("scene", type=Path, metavar="FILE")
    p.add_argument("--frames", type=_frames, required=True, metavar="N-M")
    p.add_argument("--fps", type=_fps, required=True)
    p.add_argument(
        "--mode",
        default="private",
        help="private (default), or hybrid to add cloud servers after an approval.",
    )

    p = kinds.add_parser(
        "browser",
        parents=[common, shot],
        help="Render a web animation to a take on private workers.",
    )
    p.add_argument(
        "page",
        type=Path,
        metavar="PATH",
        help="A folder or a zip with index.html at its root.",
    )
    p.add_argument("--size", type=_size, required=True, metavar="WIDTHxHEIGHT")
    p.add_argument(
        "--frames",
        type=_frames,
        required=True,
        metavar="N-M",
        help="Frame N shows N / fps seconds. The first is 0.",
    )
    p.add_argument("--fps", type=_fps, required=True)
    p.add_argument(
        "--transparent",
        action="store_true",
        help="Keep alpha in the frames. The take shows black there.",
    )


def _prompt(args: argparse.Namespace) -> str:
    if args.prompt is not None:
        return str(args.prompt)
    if args.prompt_file == "-":
        return sys.stdin.read().strip()
    return Path(args.prompt_file).read_text("utf-8").strip()


def _build(args: argparse.Namespace, client: ScenesClient) -> Submission:
    options: Options = {"paused": args.paused, "dry_run": args.dry_run}
    if args.label:
        options["label"] = args.label
    if args.key:
        options["key"] = args.key
    if args.generate_cmd == "image":
        return image(
            client,
            args.project,
            prompt=_prompt(args),
            width=args.size[0],
            height=args.size[1],
            shot=args.shot,
            model=args.model,
            seed=args.seed,
            references=args.reference,
            destination=args.destination,
            asset_id=args.asset,
            asset_item_id=args.asset_item,
            **options,
        )
    if args.generate_cmd == "video":
        review = json.loads(args.review.read_text("utf-8")) if args.review else None
        if review is not None and not isinstance(review, dict):
            raise TypeError("Expected a JSON object in --review.")
        return video(
            client,
            args.project,
            shot=args.shot,
            prompt=_prompt(args),
            model=args.model,
            audio=args.audio,
            start_frame=args.start_frame,
            end_frame=args.end_frame,
            references=args.reference,
            seconds=args.seconds,
            preset=args.preset,
            seed=args.seed,
            draft=args.draft,
            review=review,
            override=args.override,
            **options,
        )
    first, last = args.frames
    if args.generate_cmd == "render":
        return render(
            client,
            args.project,
            args.scene,
            shot=args.shot,
            start=first,
            end=last,
            fps=args.fps,
            mode=args.mode,
            **options,
        )
    return browser(
        client,
        args.project,
        args.page,
        shot=args.shot,
        width=args.size[0],
        height=args.size[1],
        start=first,
        end=last,
        fps=args.fps,
        transparent=args.transparent,
        **options,
    )


def _next(result: Submission) -> str:
    """Say what the task needs now."""
    task = result.task
    if task is None:
        raise AssertionError  # pragma: no cover
    if not result.created:
        return (
            f"This package is not new: its task is {task.state}. "
            "Use --key NAME to queue it again."
        )
    if task.state == "paused":
        return "The task is paused. Resume it in Generation."
    if task.worker_frames or task.backend == "image":
        return "The task waits for a private worker that runs this kind of work."
    return (
        "The task waits for a private worker that can run it, or for a cloud server. "
        "A cloud server starts only after a user approves the spending in Generation."
        if task.backend == "h3"
        else "The task waits until a user approves the cloud spending in Generation. "
        "Use --mode private to render without a cloud server."
    )


def _tell(text: str) -> None:
    print(f"scenes: {text}", file=sys.stderr, flush=True)


def _progress(task: GpuTaskOut) -> None:
    done = "" if task.frames_done is None else f", {task.frames_done} frames done"
    _tell(f"{task.state}, {task.progress or 0:.0%}{done}")


def run(args: argparse.Namespace, client: ScenesClient) -> tuple[dict[str, Any], int]:
    """Run `scenes generate`. Return the answer and the exit code."""
    if args.timeout is not None and not (
        args.wait and math.isfinite(args.timeout) and args.timeout > 0
    ):
        raise ValueError("--timeout needs --wait and a positive number of seconds.")
    result = _build(args, client)
    if result.task is None:
        for path in result.missing:
            how = "The task uploads it."
            if path.is_file():
                role = _media_role(path)
                how = f"Upload it: scenes media upload '{path}' --role {role}"
            _tell(f"no media_id and package hash yet: {path} is not uploaded. {how}")
        return result.request, 0
    answer: dict[str, Any] = {"created": result.created, "next": _next(result)}
    task, code = result.task, 0
    if args.wait:
        _tell(f"task {task.id}. {answer.pop('next')}")
        task = wait(client, task.id, timeout_s=args.timeout, on_change=_progress)
        if task.state not in ENDED:
            answer["timed_out"] = True
            code = 3
        elif task.state != "completed":
            _tell(f"The task is {task.state}. {task.error}".strip())
            code = 1
    from scenes_sdk.client import as_json

    return {**answer, "task": as_json(task)}, code
