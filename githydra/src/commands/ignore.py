"""Ignore command - manage the .gitignore file from the command line.

\b
Examples:
  githydra ignore list
  githydra ignore add "*.log" build/ .env
  githydra ignore remove build/
  githydra ignore template          # list the available templates
  githydra ignore template python   # append a Python template to .gitignore
"""

from pathlib import Path

import click
from githydra.src.ui.console import (
    console, print_success, print_error, create_professional_table, ICONS,
)
from githydra.src.utils.git_helper import get_repo
from githydra.src.logger import log_command

# Ready-to-use ignore templates, kept small and opinionated.
IGNORE_TEMPLATES = {
    "python": [
        "# Python",
        "__pycache__/",
        "*.py[cod]",
        "*.egg-info/",
        "build/",
        "dist/",
        ".eggs/",
        ".venv/",
        "venv/",
        ".env",
    ],
    "node": [
        "# Node",
        "node_modules/",
        "npm-debug.log*",
        "yarn-debug.log*",
        "yarn-error.log*",
        ".env",
    ],
    "java": [
        "# Java",
        "target/",
        "*.class",
        "*.jar",
        ".gradle/",
        "build/",
    ],
    "vscode": [
        "# Editors - VS Code",
        ".vscode/*",
        "!.vscode/settings.json",
        "!.vscode/extensions.json",
    ],
    "jetbrains": [
        "# Editors - JetBrains",
        ".idea/",
        "*.iml",
    ],
    "macos": [
        "# macOS",
        ".DS_Store",
    ],
    "windows": [
        "# Windows",
        "Thumbs.db",
        "Desktop.ini",
    ],
    "linux": [
        "# Linux",
        "*~",
    ],
}


def _ignore_path(repo):
    """Return the .gitignore path inside the repository root."""
    return Path(repo.working_dir) / ".gitignore"


def _read_lines(path):
    if not path.exists():
        return []
    return path.read_text(encoding="utf-8").splitlines()


@click.group('ignore')
def ignore_cmd():
    """Manage the .gitignore file (list, add, remove, templates)."""
    pass


@ignore_cmd.command('list')
def list_entries():
    """Show the current .gitignore with line numbers."""
    repo = get_repo()
    if not repo:
        return
    path = _ignore_path(repo)
    lines = _read_lines(path)
    if not lines:
        console.print(f"[yellow]No .gitignore found (or empty) at {path}[/yellow]")
        console.print("Create one with: githydra ignore template python")
        log_command('ignore list', True, 'empty')
        return

    rows = []
    for number, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            kind = "[dim]blank[/dim]"
        elif stripped.startswith("#"):
            kind = "[dim]comment[/dim]"
        else:
            kind = "[green]pattern[/green]"
        rows.append((str(number), kind, line or " "))

    table = create_professional_table(
        f"{ICONS['folder']} .gitignore ({len(lines)} lines)",
        [("Line", "bold cyan", "center"), ("Type", "bold yellow", "center"),
         ("Entry", "white", "left")],
        rows,
        show_lines=False,
    )
    console.print(table)
    log_command('ignore list', True, f"{len(lines)} lines")


@ignore_cmd.command('add')
@click.argument('patterns', nargs=-1, required=True)
def add_patterns(patterns):
    """Add one or more patterns to .gitignore (skips duplicates)."""
    repo = get_repo()
    if not repo:
        return
    path = _ignore_path(repo)
    existing = {line.strip() for line in _read_lines(path) if line.strip()}
    new = [p for p in patterns if p not in existing]
    if not new:
        console.print("[yellow]All patterns already present in .gitignore.[/yellow]")
        log_command('ignore add', True, 'no new patterns')
        return

    with open(path, "a", encoding="utf-8") as fh:
        if path.exists() and _read_lines(path):
            fh.write("\n")
        fh.write("\n".join(new) + "\n")
    print_success(f"Added {len(new)} pattern(s) to {path.name}: {', '.join(new)}")
    log_command('ignore add', True, f"{len(new)} patterns")


@ignore_cmd.command('remove')
@click.argument('patterns', nargs=-1, required=True)
def remove_patterns(patterns):
    """Remove one or more exact lines from .gitignore."""
    repo = get_repo()
    if not repo:
        return
    path = _ignore_path(repo)
    if not path.exists():
        print_error("No .gitignore file found.")
        log_command('ignore remove', False, 'no file')
        raise SystemExit(1)

    lines = _read_lines(path)
    to_remove = set(patterns)
    kept = [line for line in lines if line.strip() not in to_remove]
    removed = len(lines) - len(kept)
    if removed == 0:
        console.print("[yellow]No matching entries found in .gitignore.[/yellow]")
        log_command('ignore remove', True, 'nothing removed')
        return

    path.write_text("\n".join(kept) + "\n", encoding="utf-8")
    print_success(f"Removed {removed} entr(ies) from {path.name}")
    log_command('ignore remove', True, f"{removed} entries")


@ignore_cmd.command('template')
@click.argument('name', required=False)
def add_template(name):
    """Append a built-in ignore template (no NAME = list available)."""
    if name is None:
        table = create_professional_table(
            f"{ICONS['package']} Available .gitignore templates",
            [("Name", "bold cyan", "left"),
             ("Entries", "bold yellow", "center"),
             ("Preview", "white", "left")],
            [(k, str(len(v)), ", ".join(v[:4]) + ", ...") for k, v in IGNORE_TEMPLATES.items()],
            show_lines=False,
        )
        console.print(table)
        log_command('ignore template', True, 'listed')
        return

    repo = get_repo()
    if not repo:
        return
    if name not in IGNORE_TEMPLATES:
        print_error(f"Unknown template: {name}. Run 'githydra ignore template' to list them.")
        log_command('ignore template', False, f"unknown {name}")
        raise SystemExit(1)

    path = _ignore_path(repo)
    existing = {line.strip() for line in _read_lines(path) if line.strip()}
    entries = [line for line in IGNORE_TEMPLATES[name] if line not in existing]
    if not entries:
        console.print(f"[yellow]Template '{name}' is already fully applied.[/yellow]")
        log_command('ignore template', True, f"{name} already applied")
        return

    with open(path, "a", encoding="utf-8") as fh:
        if path.exists() and _read_lines(path):
            fh.write("\n")
        fh.write("\n".join(entries) + "\n")
    print_success(f"Applied template '{name}' ({len(entries)} new entries) to {path.name}")
    log_command('ignore template', True, f"{name} applied")
