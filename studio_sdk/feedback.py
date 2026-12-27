"""Prepare an opt-in public GitHub report from explicitly supplied text."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from typing import Any

REPOSITORY = "opendle/studio-sdk"
# A backstop for common copy/paste accidents. The owner reviews every report.
SENSITIVE = re.compile(
    r"(?i)(?:\b(?:bearer|basic)\s+\S+|(?:api[_ -]?key|credential|token|secret|password|signature)\s*[:=]\s*\S+"
    r"|(?:gh[pousr]_|github_pat_|sk-|AKIA|ASIA)[A-Za-z0-9_-]{10,}|-----BEGIN .*PRIVATE KEY"
    r"|[a-z][a-z0-9+.-]*://|(?:/Users/|/home/|[A-Z]:\\Users\\)|\b[a-f0-9]{32,}\b"
    # Studio session and API secrets use 32 random bytes encoded as URL-safe text.
    r"|[a-z0-9_-]{43,}"
    r"|[\w.+-]+@[\w.-]+\.[a-z]{2,}|!\[|<img\b|[\x00-\x08\x0b-\x1f\x7f])"
)


def add_parser(sub: Any) -> None:
    p = sub.add_parser(
        "feedback", help="Preview a public SDK issue for any Studio component."
    )
    p.add_argument(
        "--component",
        choices=("studio", "sdk", "gpugen", "gpuserver", "skills"),
        required=True,
    )
    p.add_argument("--kind", choices=("bug", "feature", "improvement"), required=True)
    p.add_argument("--title", required=True)
    p.add_argument(
        "--body", required=True, help="Plain text with synthetic examples only."
    )
    p.add_argument(
        "--publish",
        metavar="PREVIEW_ID",
        help="Send the reviewed text through your GitHub CLI account after explicit permission.",
    )


def report(args: argparse.Namespace) -> dict[str, str]:
    """Bind the publish step to exactly the previewed component, title and body."""
    title = args.title.strip()
    body = args.body.strip()
    if not title or len(title) > 180 or "\n" in title or not body or len(body) > 6000:
        raise ValueError(
            "Give a one-line title (1–180 characters) and a body (1–6000 characters)."
        )
    if SENSITIVE.search(title + "\n" + body):
        raise ValueError(
            "Remove credentials, personal details, links, file paths and identifiers. Use fictional data."
        )
    issue = {"title": f"[{args.component} · {args.kind}] {title}", "body": body}
    payload = json.dumps(issue, ensure_ascii=False)
    identifier = hashlib.sha256(payload.encode()).hexdigest()[:20]
    if args.publish is None:
        return {
            "repository": REPOSITORY,
            **issue,
            "preview_id": identifier,
            "visibility": "Public. Show this to the owner and ask before publishing.",
        }
    if args.publish != identifier:
        raise ValueError("The preview does not match. Preview the report again.")
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("STUDIO_", "GPUGEN_", "GPUSERVER_"))
    }
    env["GH_PROMPT_DISABLED"] = "1"
    result = subprocess.run(
        [
            "gh",
            "api",
            "--hostname",
            "github.com",
            "--method",
            "POST",
            f"repos/{REPOSITORY}/issues",
            "--input",
            "-",
            "--jq",
            ".html_url",
        ],
        text=True,
        input=payload,
        capture_output=True,
        env=env,
        check=False,
        timeout=45,
    )
    if result.returncode:
        raise ValueError(
            "GitHub submission failed. Check gh auth status and look for an existing issue before retrying."
        )
    return {"issue": result.stdout.strip()}
