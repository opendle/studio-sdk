"""The base of the generated methods: the shared transport with Scenes errors."""

from __future__ import annotations

from typing import TYPE_CHECKING

from scenes_sdk.transfer import UploadClient
from scenes_sdk.transport import RETRY_STATUS, ApiError, error_detail
from scenes_sdk.transport import json_object as _object
from scenes_sdk.transport import request_body as _body
from scenes_sdk.transport import segment as _segment

if TYPE_CHECKING:
    import httpx

    from scenes_sdk.models import TransitionErrorOut

__all__ = [
    "RETRY_STATUS",
    "BaseClient",
    "ScenesError",
    "_body",
    "_object",
    "_segment",
    "error_detail",
]


class ScenesError(ApiError):
    """A failed Scenes request. `status_code` is 0 for a transport error."""

    def __init__(
        self,
        method: str,
        path: str,
        status_code: int,
        detail: str,
        *,
        transition: TransitionErrorOut | None = None,
    ) -> None:
        """Keep the request and the error detail of Scenes."""
        super().__init__(method, path, status_code, detail)
        self.transition = transition


def _transition(response: httpx.Response | None) -> TransitionErrorOut | None:
    if response is None or response.status_code != 409:
        return None
    from pydantic import ValidationError

    from scenes_sdk.models import TransitionConflictOut

    try:
        return TransitionConflictOut.model_validate_json(response.content).error
    except ValidationError:
        return None


class BaseClient(UploadClient):
    """One HTTP connection pool to Scenes with a workspace API token."""

    def _error(
        self,
        method: str,
        path: str,
        status_code: int,
        detail: str,
        response: httpx.Response | None = None,
    ) -> ScenesError:
        """Return the error with the transition of a refused state change."""
        return ScenesError(
            method, path, status_code, detail, transition=_transition(response)
        )
