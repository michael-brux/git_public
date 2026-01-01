import click
from git_public import __version__
from git_public.cmd_commit import commit
from git_public.cmd_push import push
from git_public.cmd_show import show
from git_public.cmd_sync import sync

@click.group(invoke_without_command=True)
@click.version_option(version=__version__)
@click.pass_context
def main(ctx):
    if ctx.invoked_subcommand is None:
        click.echo("git-public: Git copy private repo to public repo")
        click.echo(ctx.get_help())

main.add_command(commit)
main.add_command(push)
main.add_command(show)
main.add_command(sync)

if __name__ == "__main__":
    main()
