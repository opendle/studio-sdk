"""HTTP transport of the Studio client: token auth, retries, and errors."""

from __future__ import annotations

import json
import os
import time
from typing import TYPE_CHECKING, Any, Self
from urllib.parse import quote

import httpx
from pydantic import ValidationError

from studio_sdk.auth import LoginError, api_origin, stored_login
from studio_sdk.models import TransitionConflictOut, TransitionErrorOut

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Mapping

    from pydantic import BaseModel

RETRY_STATUS = frozenset({429, 502, 503, 504})
_RETRY_METHODS = frozenset({"GET", "HEAD", "PUT", "DELETE"})


class StudioError(RuntimeError):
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
        super().__init__(f"{method} {path} failed ({status_code}): {detail}")
        self.method = method
        self.path = path
        self.status_code = status_code
        self.detail = detail
        self.transition = transition


def _transition(response: httpx.Response) -> TransitionErrorOut | None:
    if response.status_code != 409:
        return None
    try:
        return TransitionConflictOut.model_validate_json(response.content).error
    except ValidationError:
        return None


def _field_error(item: dict[str, Any]) -> str:
    """Return one refused field as `payload.image.width: the reason`."""
    where = [str(part) for part in item["loc"]]
    if where[:1] == ["body"]:
        where = where[1:]
    return f"{'.'.join(where)}: {item['msg']}" if where else str(item["msg"])


def error_detail(response: httpx.Response) -> str:
    """Return the `detail` of a Studio error answer, or the start of its text."""
    try:
        data = response.json()
    except ValueError:
        return response.text[:500]
    detail = data.get("detail", data) if isinstance(data, dict) else data
    if isinstance(detail, list) and detail:
        try:
            return "; ".join(_field_error(item) for item in detail)[:2000]
        except (KeyError, TypeError):
            pass
    return detail if isinstance(detail, str) else json.dumps(detail)[:2000]


def _segment(value: object) -> str:
    """Return VALUE quoted as one URL path segment."""
    return quote(str(value), safe="")


def _body[M: BaseModel](model: type[M], value: M | Mapping[str, Any]) -> M:
    """Return VALUE as MODEL. A mapping must pass the model checks."""
    return value if isinstance(value, model) else model.model_validate(value)


def _object(data: Any) -> dict[str, Any]:
    """Return a JSON object answer."""
    if not isinstance(data, dict):
        msg = f"Studio sent {type(data).__name__}, expected a JSON object."
        raise TypeError(msg)
    return data


class BaseClient:
    """One HTTP connection pool to Studio with a workspace API token."""

    def __init__(
        self,
        api_url: str,
        api_token: str | httpx.Auth,
        *,
        transport: httpx.BaseTransport | None = None,
        timeout_s: float = 60.0,
        retries: int = 3,
        backoff_s: float = 0.5,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        """Connect to API_URL (the Studio origin, without `/api/v1`).

        API_TOKEN is a workspace token, or the `StoredLogin` of `studio login`.

        TRANSPORT replaces the HTTP transport, for example
        `httpx.MockTransport` in tests. A GET, PUT, or DELETE, and a request
        with an `idempotency_key`, is sent again after a transport error or a
        429, 502, 503, or 504 answer, at most RETRIES times.
        """
        self.api_url = api_url.rstrip("/")
        self.retries = retries
        self.backoff_s = backoff_s
        self._sleep = sleep
        headers = {"Accept": "application/json"}
        auth = None
        if isinstance(api_token, str):
            headers["Authorization"] = f"Bearer {api_token}"
        else:
            auth = api_token
        self._http = httpx.Client(
            base_url=self.api_url,
            headers=headers,
            auth=auth,
            timeout=httpx.Timeout(timeout_s, connect=10.0),
            trust_env=False,
            transport=transport,
        )

    @classmethod
    def from_env(cls, **options: Any) -> Self:
        """Use `STUDIO_API_TOKEN` when it is set, else the sign-in of `studio login`.

        `STUDIO_API_URL` selects another origin than https://app.scenes.run.
        """
        url = api_origin()
        token = os.environ.get("STUDIO_API_TOKEN", "").strip()
        if token:
            return cls(url, token, **options)
        login = stored_login(url)
        if login is None:
            msg = f"Not signed in to {url}. Run `studio login`."
            raise LoginError(msg)
        return cls(url, login, **options)

    def close(self) -> None:
        """Close the connection pool."""
        self._http.close()

    def __enter__(self) -> Self:
        """Return the client for a `with` block."""
        return self

    def __exit__(self, *_exc: object) -> None:
        """Close the connection pool."""
        self.close()

    def _send(
        self,
        method: str,
        path: str,
        *,
        retry: bool,
        params: Mapping[str, Any] | None = None,
        json_body: Any = None,
        content: bytes | Iterator[bytes] | None = None,
        headers: Mapping[str, str] | None = None,
        ok_status: frozenset[int] = frozenset(),
        timeout_s: float | None = None,
    ) -> httpx.Response:
        """Send one request and return a success answer or an OK_STATUS answer."""
        if not path.startswith("/api/v1/") or "\\" in path:
            raise ValueError("A Studio request must use a relative API path.")
        attempts = self.retries + 1 if retry else 1
        for attempt in range(attempts):
            last = attempt == attempts - 1
            try:
                response = self._http.request(
                    method,
                    path,
                    params=params,
                    json=json_body,
                    content=content,
                    headers=headers,
                    timeout=(
                        httpx.USE_CLIENT_DEFAULT
                        if timeout_s is None
                        else httpx.Timeout(timeout_s, connect=10.0)
                    ),
                )
            except httpx.TransportError as exc:
                if last:
                    raise StudioError(
                        method, path, 0, f"{type(exc).__name__}: {exc}"
                    ) from exc
                self._sleep(self.backoff_s * 2**attempt)
                continue
            if response.status_code in RETRY_STATUS and not last:
                self._sleep(self.backoff_s * 2**attempt)
                continue
            if response.is_success or response.status_code in ok_status:
                return response
            raise StudioError(
                method,
                path,
                response.status_code,
                error_detail(response),
                transition=_transition(response),
            )
        raise AssertionError  # pragma: no cover

    def _call(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        body: BaseModel | None = None,
    ) -> Any:
        """Send one API request and return the decoded JSON answer, or None."""
        payload = (
            None
            if body is None
            else body.model_dump(mode="json", by_alias=True, exclude_unset=True)
        )
        retry = method in _RETRY_METHODS or bool(
            payload and payload.get("idempotency_key")
        )
        query = {k: v for k, v in (params or {}).items() if v is not None}
        response = self._send(
            method, path, retry=retry, params=query or None, json_body=payload
        )
        if response.status_code == 204 or not response.content:
            return None
        return response.json()
