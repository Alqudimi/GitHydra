"""Tests for the new v3.2.0 commands: doctor, changelog, ignore."""

import subprocess

from githydra import __version__


# ---------------------------------------------------------------- doctor ----

def test_doctor_healthy_repo_passes(invoke, git_repo):
    result = invoke("doctor")
    assert result.exit_code == 0, result.output
    assert "PASS" in result.output
    assert "user.name" in result.output


def test_doctor_missing_identity_fails(tmp_path, runner, monkeypatch):
    empty = tmp_path / "plain"
    empty.mkdir()
    home = tmp_path / "isolated-home"
    home.mkdir()
    subprocess.run(
        ["git", "init", "-q", "-b", "main", "."],
        cwd=empty, check=True, capture_output=True,
    )
    # isolate from any global/system git identity so the failure is deterministic
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", "/dev/null")
    monkeypatch.setenv("GIT_CONFIG_SYSTEM", "/dev/null")
    monkeypatch.chdir(empty)
    from githydra.__main__ import cli
    result = runner.invoke(cli, ["doctor"])
    assert result.exit_code == 1
    assert "FAIL" in result.output


def test_doctor_reports_githydra_version(invoke):
    result = invoke("doctor")
    assert __version__ in result.output


# -------------------------------------------------------------- changelog ----

def test_changelog_groups_by_type(invoke, git_repo):
    (git_repo / "a.txt").write_text("a\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=git_repo, check=True, capture_output=True)
    subprocess.run(
        ["git", "commit", "-q", "-m", "feat: add a.txt"],
        cwd=git_repo, check=True, capture_output=True,
    )
    subprocess.run(
        ["git", "commit", "-q", "--allow-empty", "-m", "fix: repair crash on start"],
        cwd=git_repo, check=True, capture_output=True,
    )

    result = invoke("changelog", "generate")
    assert result.exit_code == 0, result.output

    changelog = (git_repo / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## ✨ Added" in changelog
    assert "add a.txt" in changelog
    assert "## 🐛 Fixed" in changelog
    assert "repair crash on start" in changelog
    # the fixture's initial commit is conventional -> lands in Chore
    assert "## 🔧 Chore" in changelog
    assert "initial commit" in changelog


def test_changelog_custom_output_path(invoke, git_repo):
    result = invoke("changelog", "generate", "--output", "docs/CHANGES.md")
    assert result.exit_code == 0, result.output
    assert (git_repo / "docs" / "CHANGES.md").exists()


def test_changelog_empty_repo_fails(tmp_path, runner, monkeypatch):
    empty = tmp_path / "norepo"
    empty.mkdir()
    monkeypatch.chdir(empty)
    from githydra.__main__ import cli
    result = runner.invoke(cli, ["changelog", "generate"])
    # not a git repository -> clean failure, no traceback
    assert "Not a git repository" in result.output


def test_changelog_repo_without_commits_is_friendly(tmp_path, runner, monkeypatch):
    """Regression: a fresh `git init` repo (unborn HEAD) must not dump a
    raw GitPython traceback (fixed in 3.2.1)."""
    fresh = tmp_path / "fresh"
    fresh.mkdir()
    subprocess.run(
        ["git", "init", "-q", "-b", "main", "."],
        cwd=fresh, check=True, capture_output=True,
    )
    monkeypatch.chdir(fresh)
    from githydra.__main__ import cli
    result = runner.invoke(cli, ["changelog", "generate"])
    assert result.exit_code == 1
    assert "No commits found" in result.output
    assert "bad revision" not in result.output


# ------------------------------------------------------------------ ignore ---

def test_ignore_template_creates_gitignore(invoke, git_repo):
    result = invoke("ignore", "template", "python")
    assert result.exit_code == 0, result.output
    content = (git_repo / ".gitignore").read_text(encoding="utf-8")
    assert "__pycache__/" in content
    assert "*.py[cod]" in content


def test_ignore_template_listing(invoke):
    result = invoke("ignore", "template")
    assert result.exit_code == 0, result.output
    for name in ("python", "node", "java", "vscode", "jetbrains", "macos", "windows", "linux"):
        assert name in result.output


def test_ignore_template_unknown_fails(invoke, git_repo):
    result = invoke("ignore", "template", "does-not-exist")
    assert result.exit_code == 1
    assert "Unknown template" in result.output


def test_ignore_add_list_remove_cycle(invoke, git_repo):
    invoke("ignore", "add", "*.log", "build/")
    content = (git_repo / ".gitignore").read_text(encoding="utf-8")
    assert "*.log" in content and "build/" in content

    result = invoke("ignore", "list")
    assert result.exit_code == 0
    assert "*.log" in result.output

    # adding an existing pattern is a no-op, not a duplicate
    invoke("ignore", "add", "*.log")
    content = (git_repo / ".gitignore").read_text(encoding="utf-8")
    assert content.count("*.log") == 1

    result = invoke("ignore", "remove", "*.log")
    assert result.exit_code == 0, result.output
    content = (git_repo / ".gitignore").read_text(encoding="utf-8")
    assert "*.log" not in content
    assert "build/" in content
