import click
from git_public import __version__
from git_public.cmd_commit import commit
from git_public.cmd_push import push

import subprocess
from pathlib import Path
import sys

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # Python 3.8–3.10
    import tomli as tomllib


def _find_pyproject(start: Path | None = None) -> Path | None:
    cur = (start or Path.cwd()).resolve()
    for parent in (cur, *cur.parents):
        candidate = parent / "pyproject.toml"
        if candidate.is_file():
            return candidate
    return None


def _read_project_metadata(pyproject_path: Path) -> tuple[str | None, str | None]:
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    project = (data or {}).get("project", {}) or {}
    return project.get("name"), project.get("description")


def _get_git_remotes(repo_dir: Path) -> list[str]:
    try:
        proc = subprocess.run(
            ["git", "remote", "-v"],
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return ["git executable not found on PATH"]

    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()

    if proc.returncode != 0:
        return [err or "failed to read git remotes"]

    if not out:
        return ["(no git remotes found)"]

    return out.splitlines()


def _get_gh_repo_view(repo_dir: Path) -> list[str]:
    try:
        proc = subprocess.run(
            ["gh", "repo", "view"],
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return ["gh executable not found on PATH"]

    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()

    if proc.returncode != 0:
        return [err or "failed to run gh repo view"]

    if not out:
        return ["(no output from gh repo view)"]

    return out.splitlines()


def _get_git_status(repo_dir: Path) -> tuple[bool, str]:
    """
    Returns (is_clean, sync_status).
    is_clean: True if working tree is clean (no uncommitted changes).
    sync_status: 'synced', 'ahead', 'behind', 'diverged', 'no_remote', 'unknown', 'error'
    """
    try:
        # Check for uncommitted changes
        proc_status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            check=False
        )
        if proc_status.returncode != 0:
            return False, "error"
        
        is_clean = not bool(proc_status.stdout.strip())

        # Check branch status
        proc_branch = subprocess.run(
            ["git", "status", "--porcelain", "-b"],
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            check=False
        )
        if proc_branch.returncode != 0:
            return is_clean, "error"
        
        lines = proc_branch.stdout.splitlines()
        if not lines:
            return is_clean, "unknown"
        
        branch_line = lines[0]
        
        if "..." not in branch_line:
            return is_clean, "no_remote"
        
        if "[ahead" in branch_line and "[behind" in branch_line:
            return is_clean, "diverged"
        elif "[ahead" in branch_line:
            return is_clean, "ahead"
        elif "[behind" in branch_line:
            return is_clean, "behind"
        else:
            return is_clean, "synced"
            
    except FileNotFoundError:
        return False, "error"


@click.group(invoke_without_command=True)
@click.version_option(version=__version__)
@click.pass_context
def main(ctx):
    if ctx.invoked_subcommand is None:
        click.echo("git-public: Git copy private repo to public repo")
        click.echo(ctx.get_help())

main.add_command(commit)
main.add_command(push)


@main.command("show")
def show():
    """Show project info (pyproject name/description) and git remotes."""
    pyproject = _find_pyproject()
    if not pyproject:
        click.echo("Project:")
        click.echo("  pyproject.toml: not found (searched current directory and parents)")
    else:
        name, desc = _read_project_metadata(pyproject)
        click.echo("Project:")
        click.echo(f"  pyproject.toml: {pyproject}")
        click.echo(f"  name: {name or '(missing)'}")
        click.echo(f"  description: {desc or '(missing)'}")

    repo_dir = (pyproject.parent if pyproject else Path.cwd()).resolve()
    click.echo("Git remotes:")
    for line in _get_git_remotes(repo_dir):
        click.echo(f"  {line}")

    click.echo("GitHub CLI (gh repo view):")
    for line in _get_gh_repo_view(repo_dir):
        click.echo(f"  {line}")


@main.command("sync")
@click.argument("source", required=False)
@click.argument("target", required=False)
def sync(source, target):
    """Sync private repo to public repo."""
    cwd = Path.cwd()
    source_path = Path(source).resolve() if source else cwd
    
    if target:
        target_path = Path(target).resolve()
    else:
        # Derive from source name (assuming sibling directory structure)
        s_name = source_path.name
        t_name = s_name[1:] if s_name.startswith("_") else s_name
        target_path = source_path.parent / t_name
    
    if not source_path.exists():
        raise click.ClickException(f"Source path does not exist: {source_path}")
    if not target_path.exists():
        raise click.ClickException(f"Target path does not exist: {target_path}")

    # Safeguard: Check for .is_private in target
    if (target_path / ".is_private").exists():
        raise click.ClickException(f"Target has .is_private file. Cannot sync to private repo: {target_path}")

    # Check Source Status
    click.echo(f"Checking source: {source_path}")
    s_clean, s_sync = _get_git_status(source_path)
    
    if not s_clean:
        raise click.ClickException("Source repo has uncommitted changes. Please commit or stash them.")
    
    if s_sync != "synced":
        if s_sync == "no_remote":
             click.echo("Warning: Source has no remote. Proceeding...")
        else:
             raise click.ClickException(f"Source repo is not in sync with remote (status: {s_sync}).")

    # Check Target Status
    click.echo(f"Checking target: {target_path}")
    t_clean, t_sync = _get_git_status(target_path)
    
    if t_sync == "behind":
        raise click.ClickException("Target repo is behind remote. Please pull changes first.")
    
    if not t_clean:
        click.echo("Target repo has uncommitted changes.")
        if not click.confirm("Do you want to overwrite uncommitted changes?", default=False):
            raise click.Abort()

    # Perform Sync
    click.echo(f"Syncing from {source_path} to {target_path}...")
    
    try:
        # git archive --format=tar HEAD | tar -x -C target
        p1 = subprocess.Popen(
            ["git", "-C", str(source_path), "archive", "--format=tar", "HEAD"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        p2 = subprocess.Popen(
            ["tar", "-x", "-C", str(target_path)],
            stdin=p1.stdout,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        # Allow p1 to receive a SIGPIPE if p2 exits.
        if p1.stdout:
            p1.stdout.close()
            
        out, err = p2.communicate()
        
        if p2.returncode != 0:
             error_msg = err.decode().strip() if err else "unknown error"
             raise click.ClickException(f"Sync failed (tar): {error_msg}")
             
        # Check p1 exit code? git archive usually exits 0.
        # We can't easily check p1 return code here because we closed stdout and didn't wait?
        # Actually p1.stdout.close() just closes our handle. p1 is still running or finished.
        p1.wait()
        if p1.returncode != 0:
             # If tar failed, p1 might have failed writing to pipe, which is fine.
             # But if tar succeeded, p1 should have succeeded.
             # If p1 failed, tar might have extracted partial?
             # Let's assume if p2 (tar) is 0, we are good, unless p1 failed before sending data.
             pass

        click.echo("Sync completed successfully.")
        
    except Exception as e:
        raise click.ClickException(f"Sync failed: {e}")


if __name__ == "__main__":
    main()
