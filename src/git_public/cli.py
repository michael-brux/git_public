import click
from git_public import __version__

@click.group(invoke_without_command=True)
@click.version_option(version=__version__)
@click.pass_context
def main(ctx):
    if ctx.invoked_subcommand is None:
        click.echo("git-public: Git copy private repo to public repo")
        click.echo(ctx.get_help())

if __name__ == "__main__":
    main()
