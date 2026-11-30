"""Tests for the web dashboard (Flask app) and its API security."""

import subprocess

import pytest

flask = pytest.importorskip("flask")

from githydra.web.app import create_app  # noqa: E402


@pytest.fixture
def client(git_repo):
    app = create_app(str(git_repo))
    app.config["TESTING"] = True
    return app.test_client()


# ------------------------------------------------------------------ pages ----

def test_dashboard_page_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"GitHydra" in response.data or b"git" in response.data.lower()


def test_all_pages_render(client):
    for page in ("/branches", "/commits", "/stage", "/stash",
                 "/remotes", "/tags", "/analytics", "/ai-tools", "/settings"):
        response = client.get(page)
        assert response.status_code == 200, f"{page} returned {response.status_code}"


# ------------------------------------------------------------------- APIs ----

def test_api_status(client):
    response = client.get("/api/git/status")
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert data["data"]["branch"] == "main"


def test_api_branch_create_switch_delete(client, git_repo):
    response = client.post("/api/git/branches/create",
                           json={"name": "web-branch", "checkout": False})
    assert response.status_code == 200
    assert response.get_json()["success"] is True

    response = client.post("/api/git/branches/switch", json={"name": "web-branch"})
    assert response.status_code == 200

    response = client.post("/api/git/branches/switch", json={"name": "main"})
    assert response.status_code == 200

    response = client.post("/api/git/branches/delete", json={"name": "web-branch"})
    assert response.status_code == 200

    listing = client.get("/api/git/branches").get_json()
    names = [b["name"] for b in listing["data"]["branches"]]
    assert "web-branch" not in names


def test_api_tags(client, git_repo):
    subprocess.run(
        ["git", "tag", "v9.9.9"],
        cwd=git_repo, check=True, capture_output=True,
    )
    response = client.get("/api/git/tags")
    assert response.status_code == 200
    names = [t["name"] for t in response.get_json()["data"]]
    assert "v9.9.9" in names


def test_api_commits_limit(client):
    response = client.get("/api/git/commits?limit=1")
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert len(data["data"]) <= 1


def test_api_commit_requires_message(client):
    response = client.post("/api/git/commit", json={})
    assert response.status_code == 400


def test_api_remotes_list_shape(client):
    response = client.get("/api/git/remotes")
    assert response.status_code == 200
    assert response.get_json()["success"] is True


# --------------------------------------------------------------- security ----

def test_api_token_rejects_requests_without_token(git_repo):
    app = create_app(str(git_repo), auth_token="secret-token")
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.get("/api/git/status")
    assert response.status_code == 401

    response = client.get("/api/git/status?token=secret-token")
    assert response.status_code == 200

    response = client.get("/api/git/status",
                          headers={"X-GitHydra-Token": "secret-token"})
    assert response.status_code == 200


def test_api_token_does_not_protect_pages(git_repo):
    app = create_app(str(git_repo), auth_token="secret-token")
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.get("/")
    assert response.status_code == 200


def test_default_bind_is_localhost(git_repo):
    """The server must never bind to all interfaces by default."""
    import inspect
    from githydra.web import app as app_module
    signature = inspect.signature(app_module.run_web_server)
    assert signature.parameters["host"].default == "127.0.0.1"
    assert signature.parameters["debug"].default is False
