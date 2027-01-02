"""Pure-stdlib media/file role constants shared by CLI parsers and the API client."""

from __future__ import annotations

from typing import Literal

MediaRole = Literal[
    "general", "music", "audio", "video", "image", "model_3d", "document"
]

FileRole = Literal[
    "board",
    "stem",
    "start_frame",
    "end_frame",
    "keyframe",
    "caption",
    "subtitle",
    "reference",
    "document",
    "other",
]
FILE_ROLES: tuple[FileRole, ...] = (
    "board",
    "stem",
    "start_frame",
    "end_frame",
    "keyframe",
    "caption",
    "subtitle",
    "reference",
    "document",
    "other",
)
CostBasis = Literal["computed", "billed", "credits", "included"]
COST_BASES: tuple[CostBasis, ...] = ("computed", "billed", "credits", "included")

IMAGE_SUFFIXES = frozenset({".png", ".jpg", ".jpeg", ".webp"})
VIDEO_SUFFIXES = frozenset({".mp4", ".mov", ".webm", ".mkv"})
AUDIO_SUFFIXES = frozenset({".wav", ".mp3", ".flac", ".m4a", ".aac", ".ogg", ".opus"})
DOCUMENT_SUFFIXES = frozenset(
    {
        ".json",
        ".txt",
        ".md",
        ".srt",
        ".vtt",
        ".ass",
        ".pdf",
        ".py",
        ".sh",
        ".js",
        ".mjs",
        ".ts",
        ".forma",
    }
)


def media_role_for(suffix: str, stage: str) -> MediaRole:
    """Return the Scenes media role of a file from its suffix and the stage."""
    suffix = suffix.lower()
    if suffix in IMAGE_SUFFIXES:
        return "image"
    if suffix in VIDEO_SUFFIXES:
        return "video"
    if suffix in AUDIO_SUFFIXES:
        # Scenes cleanup never deletes music audio.
        return "music" if stage == "music" else "audio"
    if suffix in DOCUMENT_SUFFIXES:
        return "document"
    return "general"
