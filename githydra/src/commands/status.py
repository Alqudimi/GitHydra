"""Status command"""
import click
from githydra.src.ui.console import (
    console, 
    print_info, 
    print_success, 
    create_table, 
    create_panel, 
    print_git_status_summary,
    create_professional_table,
    ICONS
)
from githydra.src.utils.git_helper import get_repo, get_modified_files, get_untracked_files, get_staged_files
from githydra.src.logger import log_command

@click.command('status')
@click.option('--short', '-s', is_flag=True, help='Show short format')
@click.option('--summary', '-sum', is_flag=True, help='Show only summary table')
def status_cmd(short, summary):
    """Show the working tree status with beautiful UI"""
    repo = get_repo()
    if not repo:
        return
    
    try:
        try:
            current_branch = repo.active_branch.name
        except:
            current_branch = 'main (no commits yet)'
        
        staged = get_staged_files(repo)
        modified = get_modified_files(repo)
        untracked = get_untracked_files(repo)
        
        # If summary flag is set, only show the summary table
        if summary:
            print_git_status_summary(len(staged), len(modified), len(untracked))
            log_command('status', True)
            return

        if short:
            if staged:
                for f in staged:
                    console.print(f"[green]A  {f}[/green]")
            if modified:
                for f in modified:
                    console.print(f"[red]M  {f}[/red]")
            if untracked:
                for f in untracked:
                    console.print(f"[yellow]?? {f}[/yellow]")
        else:
            # Show summary at the top
            print_git_status_summary(len(staged), len(modified), len(untracked))
            
            # Detailed tables for each category
            if staged:
                table = create_professional_table(
                    f"{ICONS['success']} Changes to be committed",
                    [("File Path", "green", "left")],
                    [(f, ) for f in staged]
                )
                console.print(table)
            
            if modified:
                table = create_professional_table(
                    f"{ICONS['warning']} Changes not staged for commit",
                    [("File Path", "red", "left")],
                    [(f, ) for f in modified]
                )
                console.print(table)
                
            if untracked:
                table = create_professional_table(
                    f"{ICONS['info']} Untracked files",
                    [("File Path", "yellow", "left")],
                    [(f, ) for f in untracked]
                )
                console.print(table)
            
            if not staged and not modified and not untracked:
                console.print(create_panel("[green]Nothing to commit, working tree clean[/green]", "Status"))
        
        log_command('status', True)
        
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        log_command('status', False, str(e))
