"""Interactive menu interface for GitHydra - Enhanced with beautiful UI"""

import click
import questionary
import subprocess
import sys
from pathlib import Path
from githydra.src.ui.console import (
    console, print_success, print_error, create_panel, print_banner,
    print_section_header, ICONS, create_professional_table, print_footer,
    show_loading_animation, print_animated_notification, create_colorful_list
)
from githydra.src.logger import log_command

MAIN_MENU = {
    '1': (f'{ICONS["git"]} Repository Operations', [
        ('1', f'{ICONS["folder"]} Initialize new repository', 'init'),
        ('2', f'{ICONS["download"]} Clone repository', 'sync clone'),
        ('3', f'{ICONS["magnify"]} Show status', 'status'),
        ('4', f'{ICONS["package"]} Create archive', 'archive'),
        ('5', f'{ICONS["trash"]} Clean untracked files', 'clean'),
    ]),
    '2': (f'{ICONS["file"]} File & Staging', [
        ('1', f'{ICONS["plus"]} Stage files (interactive)', 'stage add --interactive'),
        ('2', f'{ICONS["check"]} Stage all files', 'stage add --all'),
        ('3', f'{ICONS["minus"]} Unstage files', 'stage remove --all'),
        ('4', f'{ICONS["magnify"]} Show diff', 'stage diff'),
        ('5', f'{ICONS["book"]} Show file blame', 'blame'),
    ]),
    '3': (f'{ICONS["commit"]} Commits & History', [
        ('1', f'{ICONS["save"]} Create commit', 'commit'),
        ('2', f'{ICONS["wrench"]} Amend last commit', 'commit --amend'),
        ('3', f'{ICONS["book"]} View commit log', 'log'),
        ('4', f'{ICONS["chart"]} View log graph', 'log --graph'),
        ('5', f'{ICONS["clock"]} Show reflog', 'reflog show'),
    ]),
    '4': (f'{ICONS["branch"]} Branches', [
        ('1', f'{ICONS["magnify"]} List branches', 'branch list'),
        ('2', f'{ICONS["plus"]} Create branch', 'branch create'),
        ('3', f'{ICONS["arrow"]} Switch branch', 'branch switch'),
        ('4', f'{ICONS["trash"]} Delete branch', 'branch delete'),
        ('5', f'{ICONS["merge"]} Merge branch', 'branch merge'),
    ]),
    '5': (f'{ICONS["remote"]} Remote & Sync', [
        ('1', f'{ICONS["magnify"]} List remotes', 'remote list -v'),
        ('2', f'{ICONS["plus"]} Add remote', 'remote add'),
        ('3', f'{ICONS["upload"]} Push to remote', 'sync push'),
        ('4', f'{ICONS["download"]} Pull from remote', 'sync pull'),
        ('5', f'{ICONS["sync"]} Fetch updates', 'sync fetch'),
    ]),
    '6': (f'{ICONS["sparkles"]} AI Powered Tools', [
        ('1', f'{ICONS["save"]} Generate commit message', 'ai generate-commit'),
        ('2', f'{ICONS["magnify"]} Review code file', 'ai review'),
        ('3', f'{ICONS["error"]} Detect bugs', 'ai detect-bugs'),
        ('4', f'{ICONS["info"]} Explain code', 'ai explain'),
        ('5', f'{ICONS["check"]} Check AI status', 'ai status'),
    ]),
    '7': (f'{ICONS["remote"]} GitHub Integration', [
        ('1', f'{ICONS["shield"]} Connect to GitHub', 'cloud connect-github'),
        ('2', f'{ICONS["git"]} List repositories', 'cloud repos'),
        ('3', f'{ICONS["merge"]} List Pull Requests', 'cloud pr-list'),
        ('4', f'{ICONS["rocket"]} Actions Status', 'cloud actions-status'),
        ('5', f'{ICONS["file"]} List Issues', 'cloud issues'),
    ]),
    '8': (f'{ICONS["chart"]} Project Management', [
        ('1', f'{ICONS["sparkles"]} Initialize project', 'project init'),
        ('2', f'{ICONS["sync"]} Sync GitHub Issues', 'project sync-github'),
        ('3', f'{ICONS["chart"]} Show Kanban Board', 'project kanban'),
        ('4', f'{ICONS["plus"]} Create local issue', 'project issue-create'),
        ('5', f'{ICONS["magnify"]} List local issues', 'project issues'),
    ]),
    '9': (f'{ICONS["wrench"]} Maintenance & Security', [
        ('1', f'{ICONS["shield"]} Scan for secrets', 'repair scan-secrets'),
        ('2', f'{ICONS["shield"]} Check integrity (fsck)', 'repair fsck'),
        ('3', f'{ICONS["sparkles"]} Optimize (gc)', 'repair gc'),
        ('4', f'{ICONS["info"]} Repository info', 'repair info'),
    ]),
    '0': (f'{ICONS["cross"]} Exit', []),
}

def display_main_menu():
    console.clear()
    print_banner()
    print_section_header("Main Menu", ICONS['git'])
    items = []
    for key, (category, _) in MAIN_MENU.items():
        if key != '0':
            items.append((f"[bold yellow]{key}[/bold yellow].", category, "bright_white"))
    items.append((f"[bold yellow]0[/bold yellow].", f"{ICONS['cross']} Exit", "bright_white"))
    menu_content = create_colorful_list(items, "")
    console.print(create_panel(menu_content, f"{ICONS['rocket']} Select a Category", "bright_cyan"))

def display_category_menu(category_key):
    console.clear()
    category_name, options = MAIN_MENU[category_key]
    print_section_header(category_name, ICONS['arrow'])
    items = []
    for key, description, _ in options:
        items.append((f"[bold yellow]{key}[/bold yellow].", description, "bright_white"))
    items.append((f"[bold yellow]0[/bold yellow].", f"{ICONS['arrow']} Back to main menu", "bright_white"))
    menu_content = create_colorful_list(items, "")
    console.print(create_panel(menu_content, f"{ICONS['sparkles']} Available Commands", "bright_magenta"))

@click.command('interactive')
def interactive_cmd():
    try:
        while True:
            display_main_menu()
            choice = questionary.text(f"{ICONS['arrow']} Enter your choice:", 
                                     validate=lambda x: x in MAIN_MENU.keys()).ask()
            if not choice or choice == '0':
                console.print(f"\n{ICONS['success']} [bold green]Thank you for using Githydra![/bold green]\n")
                break
            
            category_name, options = MAIN_MENU[choice]
            while True:
                display_category_menu(choice)
                sub_choice = questionary.text(f"{ICONS['arrow']} Enter your choice:",
                                             validate=lambda x: x in ['0'] + [opt[0] for opt in options]).ask()
                if sub_choice == '0': break
                selected_option = next((opt for opt in options if opt[0] == sub_choice), None)
                if selected_option:
                    _, description, command = selected_option
                    print_section_header("Executing Command", ICONS['rocket'])
                    parts = command.split()
                    githydra_path = Path(__file__).parent.parent.parent / '__main__.py'
                    try:
                        subprocess.run([sys.executable, str(githydra_path)] + parts)
                        questionary.text("\nPress Enter to continue...").ask()
                    except Exception as e:
                        print_error(f"Execution failed: {e}")
    except Exception as e:
        print_error(f"Interactive mode error: {e}")
