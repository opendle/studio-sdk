"""Browser sign-in against an in-memory server with fictional tokens."""

import time

import httpx
import pytest

from scenes_sdk import ScenesClient, auth

ORIGIN = "https://scenes.example.org"


@pytest.fixture
def server(monkeypatch):
    """Answer the OAuth requests and count the issued tokens."""
    calls = []

    def post(self, url, **request):
        assert url.startswith(f"{ORIGIN}/oauth/")
        path = url.rsplit("/", 1)[1]
        calls.append((path, request.get("data") or request.get("json")))
        data = {"client_id": "client"}
        if path == "token":
            count = sum(name == "token" for name, _ in calls)
            data = {
                "access_token": f"access-{count}",
                "refresh_token": f"refresh-{count}",
                "expires_in": 3600,
            }
        return httpx.Response(200, json=data)

    monkeypatch.setattr(httpx.Client, "post", post)
    return calls


def sign_in():
    link = auth.login(ORIGIN, remote=True)
    assert link is not None
    query = httpx.URL(link).params
    assert query["code_challenge_method"] == "S256"
    return query


def test_remote_sign_in_binds_the_answer_to_its_request(server):
    query = sign_in()
    with pytest.raises(auth.LoginError, match="not from the last"):
        auth.finish(f"{query['redirect_uri']}?code=example&state=other")
    assert auth.stored_login(ORIGIN) is None
    auth.finish(f"{query['redirect_uri']}?code=example&state={query['state']}")
    login = auth.stored_login(ORIGIN)
    assert login is not None and login.token() == "access-1"
    assert (auth.config_dir() / "login.json").stat().st_mode & 0o077 == 0
    # The address works once.
    with pytest.raises(auth.LoginError, match="No sign-in waits"):
        auth.finish(f"{query['redirect_uri']}?code=example&state={query['state']}")


def test_denied_access_stores_nothing(server):
    query = sign_in()
    with pytest.raises(auth.LoginError, match="denied"):
        auth.finish(
            f"{query['redirect_uri']}?error=access_denied&state={query['state']}"
        )
    assert auth.stored_login(ORIGIN) is None


def test_client_renews_an_old_or_replaced_token(server, monkeypatch):
    monkeypatch.setenv("SCENES_API_URL", ORIGIN)
    query = sign_in()
    auth.finish(f"{query['redirect_uri']}?code=example&state={query['state']}")
    seen = []

    def handle(request):
        seen.append(request.headers["authorization"])
        refused = seen == ["Bearer access-1"]
        return httpx.Response(401 if refused else 200, json={"items": []})

    with ScenesClient.from_env(transport=httpx.MockTransport(handle)) as client:
        client.list_projects()
        assert seen == ["Bearer access-1", "Bearer access-2"]
        record = auth.read_json(auth.config_dir() / "login.json")
        record[ORIGIN]["expires_at"] = time.time() + 5
        auth.write_private(auth.config_dir() / "login.json", record)
        client.list_projects()
    assert seen[-1] == "Bearer access-3"
    assert server[-1][1]["refresh_token"] == "refresh-2"


def test_token_of_the_environment_wins_and_no_access_names_the_command(
    server, monkeypatch
):
    with pytest.raises(auth.LoginError, match="scenes login"):
        ScenesClient.from_env()
    monkeypatch.setenv("SCENES_API_TOKEN", "example")

    def handle(request):
        assert request.url.host == "app.scenes.run"
        assert request.headers["authorization"] == "Bearer example"
        return httpx.Response(200, json={"items": []})

    with ScenesClient.from_env(transport=httpx.MockTransport(handle)) as client:
        client.list_projects()


def test_logout_revokes_the_grant(server):
    query = sign_in()
    auth.finish(f"{query['redirect_uri']}?code=example&state={query['state']}")
    assert auth.logout(ORIGIN)
    assert server[-1] == ("revoke", {"token": "refresh-1", "client_id": "client"})
    assert not auth.logout(ORIGIN)
