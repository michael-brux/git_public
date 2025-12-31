import click
from subprocess import run, CalledProcessError


@click.command("push")
def push():
    click.echo("Pushing changes to remote...")
    try:
        run(["git", "push", "origin", "master"], check=True)
        click.echo("Pushed changes to remote successfully.")
    except CalledProcessError as e:
        click.echo(f"Error pushing changes: {e}", err=True)
        raise click.Abort()