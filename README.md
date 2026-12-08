# Make It Open Source

Create a public GitHub repository from the current folder and connect git, with one command.

```console
$ cd my-project
$ mios
Please enter repository name (default my-project):
Enter repository description (optional): A small tool
my-project created successfully: https://github.com/you/my-project
Init git project & connect to remote (y or n)? y
```

## Install

Python 3.10 or newer, no other dependencies.

```bash
pipx install git+https://github.com/sharmadhiraj/MakeItOpenSource.git
```

Or clone it and run `python /path/to/MakeItOpenSource/main.py` (alias it as `mios` in `.zshrc` or `.bashrc`).

## Token

The first one found is used:

1. `GITHUB_TOKEN` environment variable
2. `access_token` in `config.py` (copy `config.example.py`)
3. `gh auth token` (GitHub CLI login)

Create a [personal access token](https://github.com/settings/tokens) with the `repo` scope (or `public_repo` for public repositories).

## Use

| Command | Result |
|---|---|
| `mios` | Asks for the name (default: folder name) and description, then offers to connect git |
| `mios q` | Folder name, no description, connects git |
| `mios -y -d "A small tool"` | No questions, with a description |
| `mios --private` | Private repository |
| `mios -n other-name` | Repository name other than the folder name |
| `mios --push` | Push the current branch after connecting |

Connecting git runs `git init` only when the folder is not a repository, and adds `origin` only when it is missing.

## Migrating from 1.x

- The token is sent as a header. The old `?access_token=` URL method was removed by GitHub, so 1.x no longer worked.
- `requests` is no longer needed.
- `config.py` still works, and `GITHUB_TOKEN` or the GitHub CLI login now take over without it.

## Test

```bash
python -m unittest discover -s tests -t .
```

MIT licensed.
