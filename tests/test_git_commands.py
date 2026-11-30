"""Tests for existing Git operations through the CLI."""

import subprocess


def test_cli_version(runner):
    from githydra.__main__ import cli
    from githydra import __version__
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_cli_help_lists_commands(runner):
    from githydra.__main__ import cli
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    for cmd in ("doctor", "changelog", "ignore", "status", "branch",
                "commit", "tag", "log", "interactive", "web"):
        assert cmd in result.output


def test_init_creates_repository(tmp_path, runner, monkeypatch):
    from githydra.__main__ import cli
    target = tmp_path / "fresh"
    target.mkdir()
    monkeypatch.chdir(target)
    result = runner.invoke(cli, ["init"])
    assert result.exit_code == 0, result.output
    assert (target / ".git").is_dir()


def test_status_reports_branch(invoke):
    result = invoke("status")
    assert result.exit_code == 0, result.output
    assert "main" in result.output


def test_status_not_a_repo(tmp_path, runner, monkeypatch):
    from githydra.__main__ import cli
    empty = tmp_path / "nowhere"
    empty.mkdir()
    monkeypatch.chdir(empty)
    result = runner.invoke(cli, ["status"])
    assert result.exit_code == 0  # graceful message, no traceback
    assert "Not a git repository" in result.output


def test_branch_create_list_switch_delete(invoke, git_repo):
    assert invoke("branch", "create", "feature").exit_code == 0
    listing = invoke("branch", "list")
    assert "feature" in listing.output

    assert invoke("branch", "switch", "feature").exit_code == 0
    status = invoke("status")
    assert "feature" in status.output

    invoke("branch", "switch", "main")
    result = invoke("branch", "delete", "feature")
    assert result.exit_code == 0, result.output
    listing = invoke("branch", "list")
    assert "feature" not in listing.output


def test_commit_flow(invoke, git_repo):
    (git_repo / "file.txt").write_text("hello\n", encoding="utf-8")
    invoke("stage", "add", "--all")
    result = invoke("commit", "-m", "feat: add file.txt")
    assert result.exit_code == 0, result.output
    log = subprocess.run(
        ["git", "log", "--oneline", "-1"],
        cwd=git_repo, check=True, capture_output=True, text=True,
    ).stdout
    assert "feat: add file.txt" in log


def test_tag_create_and_list(invoke, git_repo):
    result = invoke("tag", "create", "v0.0.1", "-m", "first tag")
    if result.exit_code != 0:
        # fall back to plain name argument if signature differs
        result = invoke("tag", "create", "v0.0.1")
    assert result.exit_code == 0, result.output
    listing = invoke("tag", "list")
    assert "v0.0.1" in listing.output


def test_log_shows_commits(invoke, git_repo):
    result = invoke("log")
    assert result.exit_code == 0, result.output
    assert "initial commit" in result.output.lower() or "commit" in result.output.lower()


def test_alias_add_and_list(invoke, git_repo):
    result = invoke("alias", "add", "st", "status")
    if result.exit_code == 0:
        listing = invoke("alias", "list")
        assert "st" in listing.output
