"""Find, join or open a public GitHub issue about Scenes.run and its tools."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import unicodedata
from importlib.metadata import version
from typing import Any
from urllib.parse import urlencode

import httpx

REPOSITORY = "scenes-run/scenes-sdk"
COMPONENTS = {
    "studio": "Scenes.run app",
    "sdk": "Python SDK or CLI",
    "skills": "Agent skills",
    "docs": "Documentation",
    "gpugen": "gpugen",
    "gpuserver": "GPU Server",
}
KINDS = ("bug", "feature", "improvement")
# Public pages that a report can name.
PUBLIC = re.compile(
    r"https://(?:scenes\.run|github\.com/scenes-run/scenes-sdk|app\.scenes\.run/settings)"
    r"(?:/[\w./#-]*+)?+(?!\.?[\w?&=%@:-])"
)
# A backstop for common copy/paste accidents. The agent still reads the text.
SENSITIVE = re.compile(
    r"(?i)(?:\b(?:bearer|basic)\s+\S+|(?:api[_ -]?key|credential|token|secret|password|signature)\s*[:=]\s*\S+"
    r"|(?:gh[pousr]_|github_pat_|sk-|AKIA|ASIA)[A-Za-z0-9_-]{10,}|-----BEGIN .*PRIVATE KEY"
    r"|[a-z][a-z0-9+.-]*://|(?:/Users/|/home/|[A-Z]:\\Users\\)|\b[a-f0-9]{32,}\b"
    # Studio session and API secrets use 32 random bytes encoded as URL-safe text.
    r"|[a-z0-9_-]{43,}"
    r"|[\w.+-]+@[\w.-]+\.[a-z]{2,}|!\[|<img\b|[\x00-\x08\x0b-\x1f\x7f])"
)
_SECURITY = re.compile(
    r"\b(?:security (?:problem|report|issue|bug|incident|flaw|breach|concern)|"
    r"vulnerab(?:le|ility|ilities)|data (?:leak|exposure|breach)|"
    r"(?:authentication|auth|login) bypass|privilege escalation|"
    r"cross.site scripting|sql injection|remote code execution|"
    r"cve-\d+|xss|ssrf|csrf)\b",
    re.IGNORECASE,
)
_COMMON = frozenset(
    [
        "about",
        "after",
        "also",
        "and",
        "any",
        "are",
        "but",
        "can",
        "cannot",
        "does",
        "for",
        "from",
        "has",
        "have",
        "how",
        "into",
        "its",
        "not",
        "should",
        "that",
        "the",
        "then",
        "there",
        "this",
        "when",
        "where",
        "which",
        "while",
        "with",
        "without",
        "you",
    ]
)
_PAGES = 3


def looks_like_security(text: str) -> bool:
    """Catch obvious security disclosures before a search or public preview."""
    normalized = " ".join(unicodedata.normalize("NFKC", text).split())
    return bool(_SECURITY.search(normalized))


def add_parser(sub: Any) -> None:
    """Register the command."""
    p = sub.add_parser(
        "feedback",
        help="Search, join or open a public issue about any part of Scenes.run.",
        description="Without --publish, nothing is sent: the command prints a preview "
        "and similar issues. Guide: https://scenes.run/docs/feedback.md",
    )
    p.add_argument("--search", metavar="WORDS", help="List similar issues only.")
    p.add_argument("--component", choices=tuple(COMPONENTS))
    p.add_argument("--kind", choices=KINDS)
    p.add_argument("--title")
    p.add_argument("--body", help="The report, or - to read it from stdin.")
    p.add_argument(
        "--issue",
        type=int,
        metavar="NUMBER",
        help="Add --body as a comment to this issue instead of a new one.",
    )
    p.add_argument(
        "--publish",
        metavar="PREVIEW_ID",
        help="Send the previewed text with your GitHub CLI account.",
    )


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]{3,}", text.lower()) if w not in _COMMON}


def similar(text: str, limit: int = 5) -> list[dict[str, Any]]:
    """Return the recent issues that share the most words with TEXT."""
    wanted = _words(text)
    found = []
    for page in range(1, _PAGES + 1):
        response = httpx.get(
            f"https://api.github.com/repos/{REPOSITORY}/issues",
            params={"state": "all", "sort": "updated", "per_page": 100, "page": page},
            headers={"Accept": "application/vnd.github+json"},
            timeout=20.0,
        )
        response.raise_for_status()
        rows = response.json()
        for row in rows:
            if "pull_request" in row:
                continue
            title = len(wanted & _words(row["title"]))
            score = 3 * title + len(wanted & _words(row.get("body") or ""))
            if score:
                found.append((score, row))
        if len(rows) < 100:
            break
    found.sort(key=lambda item: item[0], reverse=True)
    return [
        {
            "issue": row["number"],
            "title": row["title"],
            "state": row["state"],
            "comments": row["comments"],
            "url": row["html_url"],
        }
        for _, row in found[:limit]
    ]


def _similar_or_note(text: str) -> Any:
    try:
        return similar(text)
    except (httpx.HTTPError, ValueError):
        return f"Not available. Look at https://github.com/{REPOSITORY}/issues."


def _payload(args: argparse.Namespace, body: str) -> dict[str, str]:
    """Return the exact public content."""
    if args.issue is not None:
        if args.title or args.kind:
            raise ValueError("A comment on --issue takes only --component and --body.")
        return {"body": body}
    title = (args.title or "").strip()
    if not (args.component and args.kind and title):
        raise ValueError("A new issue needs --component, --kind, --title and --body.")
    if len(title) > 180 or "\n" in title:
        raise ValueError("Give a one-line title of up to 180 characters.")
    return {"title": f"[{args.component} · {args.kind}] {title}", "body": body}


def _form(args: argparse.Namespace, body: str) -> str:
    """Return the page where a user without the GitHub CLI can post the report."""
    base = f"https://github.com/{REPOSITORY}/issues"
    if args.issue is not None:
        return f"{base}/{args.issue}"
    query = urlencode(
        {
            "template": "bug.yml" if args.kind == "bug" else "idea.yml",
            "title": args.title.strip(),
            "component": COMPONENTS[args.component],
            "context": body,
        }
    )
    return f"{base}/new?{query}" if len(query) < 7000 else f"{base}/new/choose"


def _post(path: str, payload: dict[str, str]) -> str:
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("STUDIO_", "GPUGEN_", "GPUSERVER_"))
    }
    env["GH_PROMPT_DISABLED"] = "1"
    command = ["gh", "api", "--hostname", "github.com", "--method", "POST"]
    try:
        result = subprocess.run(
            [
                *command,
                f"repos/{REPOSITORY}/{path}",
                "--input",
                "-",
                "--jq",
                ".html_url",
            ],
            text=True,
            input=json.dumps(payload, ensure_ascii=False),
            capture_output=True,
            env=env,
            check=False,
            timeout=45,
        )
    except FileNotFoundError:
        msg = "Install the GitHub CLI (https://cli.github.com), or give the user the `form` link of the preview."
        raise ValueError(msg) from None
    if result.returncode:
        raise ValueError(
            "GitHub refused the report. Check `gh auth status`, and look for the "
            "report on GitHub before you try again. Without a GitHub account, give "
            "the user the `form` link of the preview."
        )
    return result.stdout.strip()


def report(args: argparse.Namespace) -> dict[str, Any]:
    """Preview a report, or publish exactly the previewed text."""
    if args.search:
        if looks_like_security(args.search):
            raise ValueError(
                "Skip GitHub search. Use studio report --kind security --body -."
            )
        return {"similar": similar(args.search)}
    body = (sys.stdin.read() if args.body == "-" else args.body or "").strip()
    if looks_like_security((args.title or "") + "\n" + body):
        raise ValueError(
            "Report security problems privately with studio report --kind security --body -."
        )
    if not body or len(body) > 6000:
        raise ValueError("Give a body of 1 to 6000 characters.")
    body += (
        f"\n\n---\nstudio {version('opendle-studio-sdk')} · {platform.system()} "
        f"· Python {platform.python_version()}"
    )
    payload = _payload(args, body)
    if SENSITIVE.search(PUBLIC.sub("", "\n".join(payload.values()))):
        raise ValueError(
            "Remove credentials, personal details, private links, file paths and "
            "identifiers. Use invented examples."
        )
    identifier = hashlib.sha256(
        json.dumps([args.issue, payload], ensure_ascii=False).encode()
    ).hexdigest()[:20]
    if args.publish is None:
        preview: dict[str, Any] = {**payload, "preview_id": identifier}
        if args.issue is None:
            preview["similar"] = _similar_or_note(payload["title"] + "\n" + body)
        else:
            preview["comment_on"] = args.issue
        preview["form"] = _form(args, body)
        preview["next"] = (
            "This becomes public. Prefer --issue NUMBER when a similar issue has the "
            "same problem. Publish with --publish PREVIEW_ID when the user gave you "
            "standing permission. If not, show them this text and ask."
        )
        return preview
    if args.publish != identifier:
        raise ValueError("The preview does not match. Preview the report again.")
    path = "issues" if args.issue is None else f"issues/{args.issue}/comments"
    return {"url": _post(path, payload)}
