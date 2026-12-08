# MakeItOpenSource

Python script (`mios`) that creates a public GitHub repo from the current folder and connects git. Standard library only.

## Commands
- Test: `python -m unittest discover -s tests -t .`
- Run: `python main.py` (or `mios` after `pipx install .`)

## Layout
- `mios.py`: all logic (token lookup, API call, git wiring, CLI); `main.py` is a thin wrapper
- `tests/`: unittest with mocked HTTP and git

## Rules
- No third-party dependencies, Python 3.10 compatible
- `config.py` holds a token and is git-ignored
- Work on master, no PR
