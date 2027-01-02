"""Public Python interface to Scenes.run."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from scenes_sdk._base import ScenesError
    from scenes_sdk.client import ScenesClient, UploadResult
    from scenes_sdk.transfer import sha256_file

__all__ = ["ScenesClient", "ScenesError", "UploadResult", "sha256_file"]


def __getattr__(name: str) -> Any:
    if name == "ScenesError":
        from scenes_sdk._base import ScenesError

        return ScenesError
    if name == "ScenesClient":
        from scenes_sdk.client import ScenesClient

        return ScenesClient
    if name == "UploadResult":
        from scenes_sdk.client import UploadResult

        return UploadResult
    if name == "sha256_file":
        from scenes_sdk.transfer import sha256_file

        return sha256_file
    msg = f"module {__name__!r} has no attribute {name!r}"
    raise AttributeError(msg)


def __dir__() -> list[str]:
    return sorted({*globals(), *__all__})
