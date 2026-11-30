#!/usr/bin/env python3
"""
Web Dashboard Command for GitHydra
"""

import click
import sys
import webbrowser
import threading
import time


@click.command('web', help='Launch GitHydra web dashboard (pip install githydra[web])')
@click.option('--port', '-p', default=5000, show_default=True, help='Port to run the web server on')
@click.option('--host', '-h', default='127.0.0.1', show_default=True,
              help='Network address to bind. Use 0.0.0.0 only on trusted networks.')
@click.option('--no-browser', is_flag=True, help='Don\'t open browser automatically')
@click.option('--debug', is_flag=True, help='Run in debug mode (development only)')
def web_cmd(port, host, no_browser, debug):
    """Launch the GitHydra web dashboard"""
    from rich.console import Console
    from rich.panel import Panel

    console = Console()

    try:
        # Flask is an optional dependency: pip install githydra[web]
        from githydra.web.app import run_web_server

        console.print(Panel.fit(
            "[bold cyan]🚀 GitHydra Web Dashboard[/bold cyan]\n"
            f"[yellow]Starting server on {host}:{port}...[/yellow]",
            border_style="cyan"
        ))

        # Open browser after a delay
        if not no_browser:
            def open_browser():
                time.sleep(1.5)
                webbrowser.open(f'http://localhost:{port}')

            threading.Thread(target=open_browser, daemon=True).start()

        # Run the web server
        run_web_server(repo_path='.', host=host, port=port, debug=debug)

    except ImportError as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}", style="red")
        console.print("[yellow]Tip:[/yellow] Install the web extras: pip install githydra[web]", style="yellow")
        sys.exit(1)
    except Exception as e:
        console.print(f"[bold red]Error starting web server:[/bold red] {str(e)}", style="red")
        sys.exit(1)
