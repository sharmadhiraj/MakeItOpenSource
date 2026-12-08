# Changelog

## 1.0.0 (unreleased)

Works again: GitHub removed `?access_token=` authentication, so the token is now sent as a header.

### Added
- Token from `GITHUB_TOKEN` or the GitHub CLI login, besides `config.py`
- `mios` command (`pyproject.toml`), flags `-n`, `-d`, `--private`, `-y`, `--push`
- Unit tests and a CI workflow

### Fixed
- Repository creation failing with 401
- `git init` and `git remote add` errors in a folder that already is a repository
- GitHub error messages are shown readably

### Removed
- The `requests` dependency and `utils.py`

### Migrating from 1.x
- Nothing to change if you use `config.py`; `GITHUB_TOKEN` or `gh auth login` also work now.
