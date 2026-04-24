"""Cloud Integration Commands - GitHub, GitLab, and Cloud Backup"""

import click
import questionary
from pathlib import Path
from githydra.src.ui.console import (
    console, print_success, print_error, print_warning, print_info,
    create_professional_table, create_panel, ICONS, print_section_header,
    show_loading_animation, print_animated_notification
)
from githydra.src.utils.git_helper import get_repo
from githydra.src.logger import log_command

try:
    from github import Github, GithubException
    GITHUB_AVAILABLE = True
except ImportError:
    GITHUB_AVAILABLE = False

def get_github_client():
    token_file = Path.home() / '.githydra' / 'github_token'
    if not token_file.exists():
        return None
    token = token_file.read_text().strip()
    return Github(token)

@click.group('cloud')
def cloud_cmd():
    """Cloud integration commands for GitHub, GitLab, and backups"""
    pass

@cloud_cmd.command('connect-github')
@click.option('--token', '-t', help='GitHub personal access token')
def connect_github(token):
    """Connect to GitHub with authentication"""
    try:
        if not GITHUB_AVAILABLE:
            print_error("PyGithub is not installed. Run: pip install PyGithub")
            return
        
        if not token:
            token = questionary.password(
                f"{ICONS['shield']} Enter GitHub Personal Access Token:",
                validate=lambda x: len(x) > 0 or "Token cannot be empty"
            ).ask()
            
            if not token:
                print_error("Authentication cancelled")
                return
        
        show_loading_animation("Connecting to GitHub", 1.5)
        
        try:
            g = Github(token)
            user = g.get_user()
            
            config_dir = Path.home() / '.githydra'
            config_dir.mkdir(exist_ok=True)
            
            with open(config_dir / 'github_token', 'w') as f:
                f.write(token)
            
            info_data = {
                'Username': user.login,
                'Name': user.name or 'N/A',
                'Email': user.email or 'N/A',
                'Public Repos': str(user.public_repos),
                'Followers': str(user.followers),
            }
            
            console.print(create_panel(
                "\n".join([f"[bold cyan]{k}:[/bold cyan] [white]{v}[/white]" for k, v in info_data.items()]),
                f"{ICONS['success']} Connected to GitHub Successfully",
                "green"
            ))
            
            print_success("GitHub token saved to ~/.githydra/github_token")
            log_command('cloud connect-github', True, f"User: {user.login}")
            
        except GithubException as e:
            print_error(f"GitHub authentication failed: {str(e)}")
            log_command('cloud connect-github', False, str(e))
        
    except Exception as e:
        print_error(f"Failed to connect to GitHub: {str(e)}")
        log_command('cloud connect-github', False, str(e))

@cloud_cmd.command('pr-list')
@click.option('--repo', '-r', help='Repository name (owner/repo)')
@click.option('--state', '-s', default='open', type=click.Choice(['open', 'closed', 'all']))
def list_prs(repo, state):
    """List GitHub Pull Requests"""
    try:
        g = get_github_client()
        if not g:
            print_error("Not connected to GitHub. Use 'githydra cloud connect-github' first")
            return
        
        if not repo:
            repo = questionary.text(f"{ICONS['arrow']} Enter repository (owner/repo):").ask()
            if not repo: return

        gh_repo = g.get_repo(repo)
        pulls = gh_repo.get_pulls(state=state)
        
        pr_data = []
        for pr in list(pulls)[:15]:
            pr_data.append((
                f"#{pr.number}",
                pr.title[:50],
                pr.user.login,
                pr.state,
                pr.updated_at.strftime('%Y-%m-%d')
            ))
        
        table = create_professional_table(
            f"Pull Requests: {repo}",
            [("ID", "yellow", "center"), ("Title", "cyan", "left"), ("Author", "magenta", "left"), ("State", "green", "center"), ("Updated", "blue", "center")],
            pr_data
        )
        console.print(table)
    except Exception as e:
        print_error(f"Failed to list PRs: {str(e)}")

@cloud_cmd.command('actions-status')
@click.option('--repo', '-r', help='Repository name (owner/repo)')
def actions_status(repo):
    """Check GitHub Actions workflow status"""
    try:
        g = get_github_client()
        if not g:
            print_error("Not connected to GitHub. Use 'githydra cloud connect-github' first")
            return
        
        if not repo:
            repo = questionary.text(f"{ICONS['arrow']} Enter repository (owner/repo):").ask()
            if not repo: return

        gh_repo = g.get_repo(repo)
        runs = gh_repo.get_workflow_runs()
        
        run_data = []
        for run in list(runs)[:10]:
            status_color = "green" if run.conclusion == "success" else "red" if run.conclusion == "failure" else "yellow"
            run_data.append((
                run.name,
                f"[{status_color}]{run.conclusion or run.status}[/{status_color}]",
                run.head_branch,
                run.created_at.strftime('%Y-%m-%d %H:%M')
            ))
        
        table = create_professional_table(
            f"Workflow Runs: {repo}",
            [("Workflow", "cyan", "left"), ("Conclusion", "white", "center"), ("Branch", "magenta", "left"), ("Date", "blue", "center")],
            run_data
        )
        console.print(table)
    except Exception as e:
        print_error(f"Failed to fetch actions: {str(e)}")

@cloud_cmd.command('repos')
@click.option('--limit', '-l', default=10, help='Number of repositories to show')
def list_repos(limit):
    """List your GitHub repositories"""
    try:
        g = get_github_client()
        if not g:
            print_error("Not connected to GitHub. Use 'githydra cloud connect-github' first")
            return
        
        user = g.get_user()
        repos_data = []
        for repo in user.get_repos()[:limit]:
            repos_data.append((
                repo.name,
                f"{'⭐' if repo.private else '🌐'} {repo.language or 'N/A'}",
                str(repo.stargazers_count),
                str(repo.forks_count),
                repo.updated_at.strftime('%Y-%m-%d')
            ))
        
        table = create_professional_table(
            f"{ICONS['git']} Your GitHub Repositories",
            [("Repository", "bold cyan", "left"), ("Type & Language", "yellow", "left"), ("Stars", "green", "center"), ("Forks", "blue", "center"), ("Updated", "magenta", "center")],
            repos_data
        )
        console.print(table)
    except Exception as e:
        print_error(f"Failed to list repositories: {str(e)}")

@cloud_cmd.command('issues')
@click.option('--repo', '-r', help='Repository name (owner/repo)')
@click.option('--state', '-s', default='open', type=click.Choice(['open', 'closed', 'all']))
def list_issues(repo, state):
    """List GitHub issues for a repository"""
    try:
        g = get_github_client()
        if not g:
            print_error("Not connected to GitHub. Use 'githydra cloud connect-github' first")
            return
        
        if not repo:
            repo = questionary.text(f"{ICONS['arrow']} Enter repository (owner/repo):").ask()
            if not repo: return
        
        gh_repo = g.get_repo(repo)
        issues = gh_repo.get_issues(state=state)
        
        issues_data = []
        for issue in list(issues)[:20]:
            issues_data.append((
                f"#{issue.number}",
                issue.title[:50],
                issue.state,
                issue.user.login,
                str(issue.comments)
            ))
        
        table = create_professional_table(
            f"Issues: {repo}",
            [("ID", "bold yellow", "center"), ("Title", "cyan", "left"), ("State", "green", "center"), ("Author", "magenta", "left"), ("Comments", "blue", "center")],
            issues_data
        )
        console.print(table)
    except Exception as e:
        print_error(f"Failed to list issues: {str(e)}")
