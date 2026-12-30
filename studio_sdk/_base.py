"""The base of the generated methods: the shared transport with Studio errors."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pydantic import ValidationError

from studio_sdk.models import TransitionConflictOut, TransitionErrorOut
from studio_sdk.transfer import UploadClient
from studio_sdk.transport import RETRY_STATUS, ApiError, error_detail
from studio_sdk.transport import json_object as _object
from studio_sdk.transport import request_body as _body
from studio_sdk.transport import segment as _segment

if TYPE_CHECKING:
    import httpx

__all__ = [
    "RETRY_STATUS",
    "BaseClient",
    "StudioError",
    "_body",
    "_object",
    "_segment",
    "error_detail",
]


class StudioError(ApiError):
    """A failed Studio request. `status_code` is 0 for a transport error."""

    def __init__(
        self,
        method: str,
        path: str,
        status_code: int,
        detail: str,
        *,
        transition: TransitionErrorOut | None = None,
    ) -> None:
        """Keep the request and the error detail of Studio."""
        super().__init__(method, path, status_code, detail)
        self.transition = transition


def _transition(response: httpx.Response | None) -> TransitionErrorOut | None:
    if response is None or response.status_code != 409:
        return None
    try:
        return TransitionConflictOut.model_validate_json(response.content).error
    except ValidationError:
        return None


class BaseClient(UploadClient):
    """One HTTP connection pool to Studio with a workspace API token."""

    def _error(
        self,
        method: str,
        path: str,
        status_code: int,
        detail: str,
        response: httpx.Response | None = None,
    ) -> StudioError:
        """Return the error with the transition of a refused state change."""
        return StudioError(
            method, path, status_code, detail, transition=_transition(response)
        )
