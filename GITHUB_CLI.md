# GitHub CLI (gh) Documentation

The GitHub CLI (`gh`) is a command-line tool that brings GitHub functionality to your terminal. It allows you to interact with GitHub repositories, issues, pull requests, and more without leaving the command line.

For the official documentation, please refer to:
[https://cli.github.com/manual/](https://cli.github.com/manual/)

## Installation

- **macOS**: `brew install gh`
- **Windows**: `winget install --id GitHub.cli` or `scoop install gh`
- **Linux**: Check the [installation guide](https://github.com/cli/cli#installation)

## Authentication

Before using `gh`, you need to authenticate:

```bash
gh auth login
```

Follow the interactive prompts to authenticate via web browser or personal access token.

## Common Commands

### Repository Operations

```bash
# Clone a repository
gh repo clone OWNER/REPO

# Create a new repository
gh repo create REPO-NAME

# View repository in browser
gh repo view --web

# Fork a repository
gh repo fork OWNER/REPO
```

### Pull Requests

```bash
# Create a pull request
gh pr create

# List pull requests
gh pr list

# View a specific pull request
gh pr view PR-NUMBER

# Checkout a pull request locally
gh pr checkout PR-NUMBER

# Merge a pull request
gh pr merge PR-NUMBER

# Review a pull request
gh pr review PR-NUMBER --approve
gh pr review PR-NUMBER --comment --body "Looks good!"
```

### Issues

```bash
# Create an issue
gh issue create

# List issues
gh issue list

# View an issue
gh issue view ISSUE-NUMBER

# Close an issue
gh issue close ISSUE-NUMBER

# Reopen an issue
gh issue reopen ISSUE-NUMBER
```

### GitHub Actions

```bash
# List workflow runs
gh run list

# View a specific run
gh run view RUN-ID

# Watch a run in real-time
gh run watch

# Re-run a workflow
gh run rerun RUN-ID
```

### Releases

```bash
# Create a release
gh release create TAG

# List releases
gh release list

# Download release assets
gh release download TAG

# View release details
gh release view TAG
```

### Gists

```bash
# Create a gist
gh gist create FILE

# List your gists
gh gist list

# View a gist
gh gist view GIST-ID
```

## Useful Flags

- `--web` or `-w`: Open in web browser
- `--json`: Output in JSON format
- `--jq`: Process JSON output with jq
- `--help` or `-h`: Show help for any command

## Examples

```bash
# Create a PR with title and body
gh pr create --title "Fix bug" --body "This fixes the issue"

# List open PRs assigned to you
gh pr list --assignee @me --state open

# View workflow runs for a specific workflow
gh run list --workflow=ci.yml

# Create a repository from a template
gh repo create my-project --template OWNER/TEMPLATE

# Clone and navigate into a repository
gh repo clone OWNER/REPO && cd REPO
```

## Configuration

View and modify `gh` configuration:

```bash
# View current configuration
gh config list

# Set default editor
gh config set editor vim

# Set default git protocol
gh config set git_protocol ssh
```

## Aliases

Create custom shortcuts:

```bash
# Create an alias
gh alias set prs 'pr list --state open'

# Use the alias
gh prs
```

## Tips

1. Use `gh` for quick GitHub operations without leaving the terminal
2. Combine with `jq` for powerful JSON processing: `gh pr list --json number,title | jq`
3. Use `--web` flag to quickly open GitHub pages in your browser
4. Create aliases for frequently used commands
5. Use tab completion for faster command input (configure in your shell)

## Additional Resources

- [GitHub CLI Manual](https://cli.github.com/manual/)
- [GitHub CLI Repository](https://github.com/cli/cli)
- [GitHub CLI Extensions](https://github.com/topics/gh-extension)

