"""Doctor command - health check for Git, the repository and the environment.

Runs a battery of quick checks and reports a table of results:

- Git binary present and its version
- Current directory is a Git repository
- ``user.name`` / ``user.email`` configured (required to commit)
- Uncommitted / untracked files (warning)
- Remotes configured (warning if missing)
- Tracked files larger than 10 MB (warning)
- ``.gitignore`` present (warning if missing)
- Optional extras: Flask (web dashboard) and google-genai (AI tools)

Exit code 0 = all critical checks passed (warnings allowed),
exit code 1 = at least one critical check failed.
"""

import shutil
import subprocess
from pathlib import Path

import click
from githydra.src.ui.console import (
    console, create_professional_table, create_panel, ICONS,
)
from githydra.src.logger import log_command

# tracked files above this size (bytes) trigger a warning
LARGE_FILE_LIMIT = 10 * 1024 * 1024

MIN_GIT_VERSION = (2, 20)


def _git_version():
    """Return the installed git version as a tuple, or None."""
    if shutil.which("git") is None:
        return None
    try:
        out = subprocess.run(
            ["git", "--version"], capture_output=True, text=True, check=True
        ).stdout.strip()
        # "git version 2.43.0"
        part = out.split()[-1]
        return tuple(int(x) for x in part.split(".")[:2])
    except Exception:
        return None


def _repo_checks(repo_path):
    """Return (rows, critical_failures) for checks that need a repository."""
    import git as gitpython

    rows = []
    failures = 0
    try:
        repo = gitpython.Repo(repo_path, search_parent_directories=True)
    except Exception:
        rows.append((
            "Repository", "fail",
            "Not a git repository. Run 'githydra init' to create one.",
        ))
        return rows, 1

    rows.append(("Repository", "pass", f"Valid repository at {repo.working_dir}"))

    # identity checks
    for option, label in (("name", "user.name"), ("email", "user.email")):
        value = None
        try:
            value = repo.config_reader().get_value("user", option, default="")
        except Exception:
            value = None
        if value:
            rows.append((f"git config {label}", "pass", value))
        else:
            rows.append((
                f"git config {label}", "fail",
                "Not set - commits will fail. Fix with: githydra config set",
            ))
            failures += 1

    # uncommitted work
    dirty = [i.a_path for i in repo.index.diff(None) if i.a_path]
    untracked = repo.untracked_files
    if dirty or untracked:
        rows.append((
            "Working tree", "warn",
            f"{len(dirty)} modified, {len(untracked)} untracked file(s)",
        ))
    else:
        rows.append(("Working tree", "pass", "Clean"))

    # remotes
    if repo.remotes:
        names = ", ".join(r.name for r in repo.remotes)
        rows.append(("Remotes", "pass", names))
    else:
        rows.append((
            "Remotes", "warn",
            "No remote configured. Add one with 'githydra remote add'.",
        ))

    # large tracked files
    large = []
    try:
        for item in repo.index.entries:  # staged entries
            path = item[0]
            full = Path(repo.working_dir) / path
            try:
                if full.stat().st_size > LARGE_FILE_LIMIT:
                    large.append(path)
            except OSError:
                continue
    except Exception:
        pass
    if large:
        rows.append((
            "Large files", "warn",
            f"{len(large)} tracked file(s) > 10 MB, e.g. {large[0]}",
        ))
    else:
        rows.append(("Large files", "pass", "No tracked file over 10 MB"))

    # .gitignore
    if (Path(repo.working_dir) / ".gitignore").exists():
        rows.append((".gitignore", "pass", "Present"))
    else:
        rows.append((
            ".gitignore", "warn",
            "Missing. Create one with 'githydra ignore template python'.",
        ))

    return rows, failures


def _environment_rows():
    rows = []
    version = _git_version()
    if version is None:
        rows.append(("Git binary", "fail", "git not found on PATH"))
        return rows, 1
    status = "pass" if version >= MIN_GIT_VERSION else "warn"
    rows.append(("Git binary", status, f"git {version[0]}.{version[1]}"))

    rows.append(("GitHydra", "pass", __import__("githydra").__version__))

    # optional extras
    try:
        import flask  # noqa: F401
        rows.append(("Extra: web (Flask)", "pass", "installed"))
    except ImportError:
        rows.append((
            "Extra: web (Flask)", "warn",
            "Not installed - 'pip install githydra[web]' for the dashboard",
        ))

    try:
        from google import genai  # noqa: F401
        rows.append(("Extra: AI (google-genai)", "pass", "installed"))
    except ImportError:
        rows.append((
            "Extra: AI (google-genai)", "warn",
            "Not installed - 'pip install githydra[ai]' for AI tools",
        ))

    return rows, 0


@click.command('doctor')
@click.argument('path', default='.', type=click.Path(exists=False))
def doctor_cmd(path):
    """Health check: Git, the repository and optional components.

    \b
    Examples:
      githydra doctor
      githydra doctor /path/to/repo
    """
    env_rows, env_failures = _environment_rows()
    repo_rows, repo_failures = _repo_checks(path)
    all_rows = env_rows + repo_rows

    style_map = {"pass": "[green]PASS[/green]", "warn": "[yellow]WARN[/yellow]",
                 "fail": "[red]FAIL[/red]"}
    table = create_professional_table(
        f"{ICONS['shield']} GitHydra Doctor - Health Report",
        [
            ("Check", "bold cyan", "left"),
            ("Result", "bold yellow", "center"),
            ("Details", "white", "left"),
        ],
        [(name, style_map[status], detail) for name, status, detail in all_rows],
        show_lines=False,
    )
    console.print(table)

    pass_count = sum(1 for r in all_rows if r[1] == "pass")
    warn_count = sum(1 for r in all_rows if r[1] == "warn")
    fail_count = sum(1 for r in all_rows if r[1] == "fail")

    if fail_count == 0:
        console.print(create_panel(
            f"{ICONS['success']} [bold green]{pass_count} passed[/bold green], "
            f"{warn_count} warning(s), no failures.",
            "Summary", "green"
        ))
        log_command('doctor', True)
    else:
        console.print(create_panel(
            f"{ICONS['error']} [bold red]{fail_count} failure(s)[/bold red], "
            f"{pass_count} passed, {warn_count} warning(s). Fix the items marked FAIL.",
            "Summary", "red"
        ))
        log_command('doctor', False, f"{fail_count} failures")
        raise SystemExit(1)
