import click
import subprocess
from pathlib import Path
from datetime import datetime

@click.command("commit")
@click.argument("message", required=True)
def commit(message):
    """Commit changes to the repository"""
    click.echo(f"Committing changes with message: {message}")
    
    # Get today's date at 00:00:00
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    # Format as ISO 8601 format that git accepts (e.g. 2023-10-27T00:00:00)
    date_str = today.isoformat()

    try:
        subprocess.run(["git", "add", "."], check=True)
        # Use --date to set the author date
        subprocess.run(["git", "commit", "-m", message, "--date", date_str], check=True)
        click.echo(f"Changes committed successfully with date {date_str}.")
    except subprocess.CalledProcessError as e:
        click.echo(f"Error committing changes: {e}", err=True)
        raise click.Abort()
