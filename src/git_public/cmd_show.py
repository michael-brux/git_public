import click
import subprocess
import sys
from pathlib import Path

if sys.version_info >= (3, 11):
    # tomllib — Parse TOML files
    # Added in version 3.11.
    import tomllib
else:
    # A version of Tomli, the tomllib module, was added to the standard library in Python 3.11 via PEP 680.
    # Tomli continues to provide a backport on PyPI for Python versions where the standard library module is
    # not available and that have not yet reached their end-of-life.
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


@click.command("show")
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
