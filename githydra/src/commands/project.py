"""Project Management Commands - Issues, Milestones, Boards"""

import click
import questionary
import json
from pathlib import Path
from datetime import datetime
from githydra.src.ui.console import (
    console, print_success, print_error, print_warning, print_info,
    create_professional_table, create_panel, ICONS, print_section_header,
    create_colorful_list, print_animated_notification
)
from githydra.src.utils.git_helper import get_repo
from githydra.src.logger import log_command
from githydra.src.commands.cloud import get_github_client

PROJECT_DIR = Path.home() / '.githydra' / 'projects'

def ensure_project_dir():
    PROJECT_DIR.mkdir(parents=True, exist_ok=True)

def get_project_file(repo_path: Path) -> Path:
    return PROJECT_DIR / f"{repo_path.name}.json"

def load_project_data(project_file: Path) -> dict:
    if not project_file.exists():
        return {'issues': [], 'milestones': [], 'sprints': [], 'labels': ['bug', 'feature']}
    try:
        with open(project_file, 'r') as f:
            return json.load(f)
    except Exception:
        return {'issues': [], 'milestones': [], 'sprints': [], 'labels': []}

def save_project_data(project_file: Path, data: dict):
    with open(project_file, 'w') as f:
        json.dump(data, f, indent=2)

@click.group('project')
def project_cmd():
    """Project management commands"""
    pass

@project_cmd.command('sync-github')
@click.option('--repo', '-r', help='GitHub repository (owner/repo)')
def sync_github_issues(repo):
    """Sync local project issues with GitHub Issues"""
    try:
        g = get_github_client()
        if not g:
            print_error("Not connected to GitHub. Use 'githydra cloud connect-github' first")
            return
        
        if not repo:
            repo = questionary.text(f"{ICONS['arrow']} Enter GitHub repository (owner/repo):").ask()
            if not repo: return

        gh_repo = g.get_repo(repo)
        gh_issues = gh_repo.get_issues(state='open')
        
        project_file = get_project_file(Path.cwd())
        data = load_project_data(project_file)
        
        show_loading_animation(f"Syncing issues from {repo}", 1.0)
        
        new_count = 0
        for gh_issue in gh_issues:
            if not any(i.get('github_id') == gh_issue.id for i in data['issues']):
                data['issues'].append({
                    'id': len(data['issues']) + 1,
                    'github_id': gh_issue.id,
                    'title': gh_issue.title,
                    'description': gh_issue.body or "",
                    'priority': 'medium',
                    'status': 'open',
                    'created': datetime.now().isoformat(),
                    'labels': [l.name for l in gh_issue.labels]
                })
                new_count += 1
        
        save_project_data(project_file, data)
        print_success(f"Synced {new_count} new issues from GitHub!")
        log_command('project sync-github', True, f"Repo: {repo}")
    except Exception as e:
        print_error(f"Sync failed: {str(e)}")

@project_cmd.command('kanban')
def kanban_board():
    """Display a professional Kanban board in the terminal"""
    try:
        project_file = get_project_file(Path.cwd())
        if not project_file.exists():
            print_error("Project not initialized. Run 'githydra project init' first")
            return
        
        data = load_project_data(project_file)
        issues = data.get('issues', [])
        
        todo = [f"#{i['id']} {i['title'][:30]}" for i in issues if i['status'] == 'open' and i['priority'] != 'urgent']
        urgent = [f"#{i['id']} {i['title'][:30]}" for i in issues if i['status'] == 'open' and i['priority'] == 'urgent']
        done = [f"#{i['id']} {i['title'][:30]}" for i in issues if i['status'] == 'closed']
        
        max_len = max(len(todo), len(urgent), len(done), 1)
        board_rows = []
        for i in range(max_len):
            board_rows.append((
                todo[i] if i < len(todo) else "",
                urgent[i] if i < len(urgent) else "",
                done[i] if i < len(done) else ""
            ))
            
        table = create_professional_table(
            f"{ICONS['chart']} Project Kanban Board",
            [("TODO", "cyan", "left"), ("URGENT", "red", "left"), ("DONE", "green", "left")],
            board_rows,
            show_lines=True
        )
        console.print(table)
    except Exception as e:
        print_error(f"Failed to show board: {str(e)}")

@project_cmd.command('init')
@click.option('--name', '-n', help='Project name')
def init_project(name):
    """Initialize project management for repository"""
    try:
        repo = get_repo()
        if not repo: return
        ensure_project_dir()
        if not name:
            name = questionary.text(f"{ICONS['arrow']} Project name:", default=Path.cwd().name).ask()
        
        project_file = get_project_file(Path.cwd())
        data = {
            'name': name,
            'created': datetime.now().isoformat(),
            'issues': [],
            'milestones': [],
            'labels': ['bug', 'feature', 'urgent']
        }
        save_project_data(project_file, data)
        print_success(f"Project '{name}' initialized successfully")
    except Exception as e:
        print_error(f"Failed to initialize project: {str(e)}")
