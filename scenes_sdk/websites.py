"""The `scenes website` commands: a website of Scenes.run as a local folder."""

from __future__ import annotations

import json
import tempfile
import zipfile
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    import argparse

    from scenes_sdk.client import ScenesClient
    from scenes_sdk.models import SiteOut


def add_parser(sub: Any) -> None:
    """Register `website` and its commands."""
    p = sub.add_parser(
        "website",
        help="Read, upload, preview and publish public websites.",
        description="Work on a website as a folder. Needs the role admin. "
        "SITE is the ID or the name before .scenes.show.",
    )
    site = p.add_subparsers(dest="website_cmd", required=True)
    site.add_parser("list", help="List the websites of the workspace.")
    site.add_parser("guide", help="Print how to build a website or move one here.")

    def command(name: str, text: str) -> argparse.ArgumentParser:
        found: argparse.ArgumentParser = site.add_parser(name, help=text)
        found.add_argument("site", metavar="SITE", help="Website ID or name.")
        return found

    command("read", "Show the settings, versions, domains and status.")
    p = command("data", "Show the public data that the pages get.")
    p.add_argument("--release", metavar="SLUG", help="Also the details of a release.")
    command("releases", "List the releases of the website, also before they are out.")
    p = command("pull", "Download a version to a new folder.")
    p.add_argument("folder", type=Path, metavar="DIR")
    p.add_argument("--version", metavar="VERSION_ID", help="Default: the newest.")
    p = command("push", "Upload a folder as a new version. It is not live.")
    p.add_argument("folder", type=Path, metavar="DIR")
    p.add_argument("--note", default="", help="What changed.")
    p.add_argument("--preview", action="store_true", help="Also make a preview link.")
    p = command("preview", "Make a private link that works for one hour.")
    p.add_argument("version", nargs="?", metavar="VERSION_ID", help="Default: newest.")
    p = command("settings", "Change the settings. They apply to the live website.")
    p.add_argument("--file", type=Path, help="JSON object with the changed settings.")
    p.add_argument("--css", type=Path, help="CSS file for the release pages.")
    p = command("publish", "Publish a version that the owner approved.")
    p.add_argument("version", metavar="VERSION_ID")


def find(client: ScenesClient, name: str) -> SiteOut:
    """Return a website by its ID or its name."""
    for site in client.list_websites().items:
        if name in (site.id, site.name):
            return site
    raise ValueError(f"No website {name!r} in this workspace. Try: scenes website list")


def pack(folder: Path, target: Path) -> int:
    """Write the files of FOLDER to a ZIP and return their number. Skip hidden files."""
    if not (folder / "index.html").is_file():
        raise ValueError(f"{folder}: a website needs index.html in this folder.")
    names = []
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder)
        if any(part.startswith(".") and part != ".well-known" for part in name.parts):
            continue
        # A link can lead out of the folder.
        if path.is_symlink():
            raise ValueError(f"{path}: replace the link by a file.")
        if path.is_file():
            names.append(name)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in names:
            archive.write(folder / name, name.as_posix())
    return len(names)


def unpack(archive: Path, folder: Path) -> int:
    """Write a downloaded version to FOLDER and return the number of files."""
    root = folder.resolve()
    with zipfile.ZipFile(archive) as source:
        names = [item for item in source.infolist() if not item.is_dir()]
        for item in names:
            if not (root / item.filename).resolve().is_relative_to(root):
                raise ValueError(f"The version has an unsafe path: {item.filename}")
        source.extractall(root, names)
    return len(names)


def _summary(site: SiteOut) -> dict[str, Any]:
    return {
        "id": site.id,
        "name": site.name,
        "title": site.title,
        "url": site.url,
        "status": site.status,
        "live_version_id": site.live_version_id,
        "newest_version_id": _newest(site),
    }


def _newest(site: SiteOut) -> str | None:
    newest = max(site.versions, key=lambda item: item.number, default=None)
    return newest.id if newest else None


def _pull(args: argparse.Namespace, client: ScenesClient) -> dict[str, Any]:
    site = find(client, args.site)
    version = args.version or _newest(site)
    if version is None:
        raise ValueError(f"{site.name} has no version yet.")
    if args.folder.exists() and (
        not args.folder.is_dir() or any(args.folder.iterdir())
    ):
        raise ValueError(f"{args.folder} is not empty. Choose a new folder.")
    with tempfile.TemporaryDirectory() as work:
        archive = client.download_website(site.id, version, Path(work) / "site.zip")
        count = unpack(archive, args.folder)
    return {"version_id": version, "files": count, "folder": str(args.folder)}


def _push(args: argparse.Namespace, client: ScenesClient) -> dict[str, Any]:
    from scenes_sdk.client import as_json

    with tempfile.TemporaryDirectory() as work:
        archive = Path(work) / "site.zip"
        pack(args.folder, archive)
        site = find(client, args.site)
        version = client.upload_website(site.id, archive, note=args.note).version
    answer: dict[str, Any] = {"version": as_json(version)}
    if args.preview:
        preview = client.preview_website(site.id, {"version_id": version.id})
        answer["preview_url"] = preview.url
    return answer


def _settings(args: argparse.Namespace) -> dict[str, Any]:
    body = json.loads(args.file.read_text("utf-8")) if args.file else {}
    if not isinstance(body, dict):
        raise TypeError("Expected a JSON object in --file.")
    if args.css:
        body["css"] = args.css.read_text("utf-8")
    if not body:
        raise ValueError("Give --file or --css.")
    return body


def run(args: argparse.Namespace, client: ScenesClient) -> object:
    """Run a `website` command and return its answer. A string is plain text."""
    from scenes_sdk.client import as_json

    match args.website_cmd:
        case "list":
            return [_summary(site) for site in client.list_websites().items]
        case "guide":
            return client.read_website_guide().guide
        case "pull":
            return _pull(args, client)
        case "push":
            return _push(args, client)
        case "settings":
            body = _settings(args)
            site = find(client, args.site)
            return as_json(client.update_website(site.id, body).site)
    site = find(client, args.site)
    match args.website_cmd:
        case "data":
            return as_json(client.read_website_data(site.id, release=args.release))
        case "releases":
            return as_json(client.list_website_releases(site.id))["items"]
        case "preview":
            body = {"version_id": args.version or _newest(site)}
            return as_json(client.preview_website(site.id, body))
        case "publish":
            body = {"version_id": args.version}
            return _summary(client.publish_website(site.id, body).site)
    return as_json(site)
