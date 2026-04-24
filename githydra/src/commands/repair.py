"""Repository repair and maintenance commands"""

import click
import re
from githydra.src.ui.console import (
    console, print_success, print_error, print_info, create_panel, 
    create_progress, create_professional_table, ICONS
)
from githydra.src.utils.git_helper import get_repo
from githydra.src.logger import log_command

@click.group('repair')
def repair_cmd():
    """Repository maintenance and repair operations"""
    pass

@repair_cmd.command('scan-secrets')
@click.option('--path', '-p', default='.', help='Path to scan')
def scan_secrets(path):
    """Scan for potential secrets and API keys in the repository"""
    try:
        print_info(f"{ICONS['shield']} Scanning for secrets in {path}...")
        
        # Common patterns for secrets
        patterns = {
            'GitHub Token': r'ghp_[a-zA-Z0-9]{36}',
            'Generic API Key': r'(?i)(api_key|apikey|secret|password|token)["\s:=]+[a-zA-Z0-9_\-]{16,}',
            'AWS Access Key': r'AKIA[0-9A-Z]{16}',
            'Slack Webhook': r'https://hooks.slack.com/services/T[a-zA-Z0-9_]+/B[a-zA-Z0-9_]+/[a-zA-Z0-9_]+',
            'Private Key': r'-----BEGIN (RSA|EC|DSA|OPENSSH) PRIVATE KEY-----'
        }
        
        findings = []
        import os
        
        for root, dirs, files in os.walk(path):
            if '.git' in root: continue
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', errors='ignore') as f:
                        content = f.read()
                        for name, pattern in patterns.items():
                            matches = re.finditer(pattern, content)
                            for match in matches:
                                line_no = content.count('\n', 0, match.start()) + 1
                                findings.append((name, file, str(line_no), "[red]High[/red]"))
                except Exception:
                    continue

        if findings:
            table = create_professional_table(
                f"{ICONS['warning']} Potential Secrets Detected",
                [("Type", "cyan", "left"), ("File", "yellow", "left"), ("Line", "white", "center"), ("Risk", "red", "center")],
                findings
            )
            console.print(table)
            print_warning("Please ensure these secrets are not committed to the repository!")
        else:
            print_success(f"{ICONS['success']} No secrets detected in the scanned files.")
            
        log_command('repair scan-secrets', True)
    except Exception as e:
        print_error(f"Scan failed: {str(e)}")

@repair_cmd.command('fsck')
@click.option('--full', is_flag=True, help='Full integrity check')
def fsck(full):
    """Check repository integrity"""
    repo = get_repo()
    if not repo: return
    
    try:
        print_info("Checking repository integrity...")
        with create_progress() as progress:
            task = progress.add_task("Running fsck...", total=100)
            result = repo.git.fsck('--full' if full else None)
            progress.update(task, completed=100)
        
        if result: console.print(f"[dim]{result}[/dim]")
        print_success("Repository integrity check completed successfully")
        log_command('repair fsck', True)
    except Exception as e:
        print_error(f"Integrity check failed: {str(e)}")

@repair_cmd.command('gc')
@click.option('--aggressive', is_flag=True, help='Aggressive optimization')
def gc(aggressive):
    """Optimize and clean up repository"""
    repo = get_repo()
    if not repo: return
    
    try:
        print_info("Optimizing repository...")
        with create_progress() as progress:
            task = progress.add_task("Running garbage collection...", total=100)
            if aggressive:
                repo.git.gc('--aggressive', '--prune=now')
            else:
                repo.git.gc('--auto')
            progress.update(task, completed=100)
        print_success("Repository optimized successfully")
        log_command('repair gc', True)
    except Exception as e:
        print_error(f"Optimization failed: {str(e)}")
