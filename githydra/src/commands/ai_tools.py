import click
from rich.console import Console
from rich.panel import Panel
import git
from githydra.src.ai_service import ai_service

console = Console()


@click.group()
def ai():
    """AI-powered tools for code review and commit messages."""
    pass


@ai.command()
@click.option('--repo', '-r', default='.', help='Repository path')
def generate_commit(repo):
    """Generate AI-powered commit message from staged changes."""
    if not ai_service.is_enabled():
        console.print("[yellow]AI service is disabled. Set GEMINI_API_KEY or use Ollama to enable.[/yellow]")
        return
    
    try:
        repo_obj = git.Repo(repo)
        
        if not repo_obj.index.diff("HEAD"):
            console.print("[yellow]No staged changes found.[/yellow]")
            return
        
        diff = repo_obj.git.diff("HEAD", "--staged")
        files = [item.a_path for item in repo_obj.index.diff("HEAD")]
        
        console.print("[cyan]Generating commit message...[/cyan]")
        message = ai_service.generate_commit_message_internal(diff, files)
        
        if message:
            console.print(Panel(
                f"[bold green]Suggested Commit Message:[/bold green]\n\n{message}",
                border_style="green"
            ))
            
            if click.confirm("Use this commit message?"):
                repo_obj.index.commit(message)
                console.print("[green]✓ Committed successfully![/green]")
        else:
            console.print("[red]Failed to generate commit message[/red]")
    
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@ai.command()
@click.argument('file_path')
def review(file_path):
    """Review code file and suggest improvements."""
    if not ai_service.is_enabled():
        console.print("[yellow]AI service is disabled. Set GEMINI_API_KEY or use Ollama to enable.[/yellow]")
        return
    
    try:
        with open(file_path, 'r') as f:
            code = f.read()
        
        console.print(f"[cyan]Reviewing {file_path}...[/cyan]")
        review_result = ai_service.review_code_internal(code)
        
        if review_result:
            console.print(Panel(
                f"[bold green]Code Review Results[/bold green]\n\n" +
                f"{review_result.get('review', 'No detailed review available.')}",
                border_style="green"
            ))
        else:
            console.print("[red]Failed to review code[/red]")
    
    except FileNotFoundError:
        console.print(f"[red]File not found: {file_path}[/red]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@ai.command()
@click.argument('file_path')
def detect_bugs(file_path):
    """Detect potential bugs in code file."""
    if not ai_service.is_enabled():
        console.print("[yellow]AI service is disabled. Set GEMINI_API_KEY or use Ollama to enable.[/yellow]")
        return
    
    try:
        with open(file_path, 'r') as f:
            code = f.read()
        
        console.print(f"[cyan]Detecting bugs in {file_path}...[/cyan]")
        bugs_result = ai_service.detect_bugs_internal(code)
        
        if bugs_result and bugs_result.get('bugs'):
            console.print(Panel(
                "[bold red]Potential Bugs Detected:[/bold red]\n\n" +
                f"{bugs_result['bugs']}",
                border_style="red"
            ))
        else:
            console.print("[green]No bugs detected or failed to analyze.[/green]")
    
    except FileNotFoundError:
        console.print(f"[red]File not found: {file_path}[/red]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@ai.command()
@click.argument('file_path')
def explain(file_path):
    """Explain code file in simple terms."""
    if not ai_service.is_enabled():
        console.print("[yellow]AI service is disabled. Set GEMINI_API_KEY or use Ollama to enable.[/yellow]")
        return
    
    try:
        with open(file_path, 'r') as f:
            code = f.read()
        
        console.print(f"[cyan]Explaining {file_path}...[/cyan]")
        explanation = ai_service.explain_code_internal(code)
        
        if explanation:
            console.print(Panel(
                f"[bold blue]Code Explanation[/bold blue]\n\n{explanation}",
                border_style="blue"
            ))
        else:
            console.print("[red]Failed to generate explanation[/red]")
    
    except FileNotFoundError:
        console.print(f"[red]File not found: {file_path}[/red]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@ai.command()
def status():
    """Check AI service status."""
    if ai_service.is_enabled():
        console.print(f"[green]✓ AI Service is ENABLED[/green]")
        console.print(f"  Provider: [cyan]{ai_service.provider.capitalize()}[/cyan]")
        if ai_service.provider == "ollama":
            console.print(f"  Model: [cyan]{ai_service.ollama_model}[/cyan]")
    else:
        console.print("[yellow]○ AI Service is DISABLED[/yellow]")
        console.print("  To enable, set GEMINI_API_KEY for Gemini")
        console.print("  Or set GITHYDRA_AI_PROVIDER=ollama and ensure Ollama is running.")
