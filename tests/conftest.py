"""Shared pytest fixtures for the GitHydra test suite."""

import subprocess

import pytest
from click.testing import CliRunner

from githydra.__main__ import cli


def run_git(args, cwd):
    """Run a git command inside a repo directory."""
    subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def runner():
    """Click test runner for the githydra CLI."""
    return CliRunner()


@pytest.fixture
def git_repo(tmp_path, monkeypatch):
    """An initialized git repository with identity and one commit.

    The test's working directory is changed into the repo so that CLI
    commands operating on "." act on this repository.
    """
    repo_dir = tmp_path / "repo"
    repo_dir.mkdir()
    run_git(["init", "-q", "-b", "main", "."], repo_dir)
    run_git(["config", "user.name", "Test User"], repo_dir)
    run_git(["config", "user.email", "test@example.com"], repo_dir)
    (repo_dir / "README.md").write_text("# demo\n", encoding="utf-8")
    run_git(["add", "."], repo_dir)
    run_git(["commit", "-q", "-m", "chore: initial commit"], repo_dir)
    monkeypatch.chdir(repo_dir)
    return repo_dir


@pytest.fixture
def invoke(runner, git_repo):
    """Invoke the githydra CLI from inside the fixture repository."""

    def _invoke(*args):
        return runner.invoke(cli, list(args))

    return _invoke
