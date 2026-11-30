# Changelog

All notable changes to GitHydra are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
You can also generate a fresh changelog from your own commit history at any
time with `githydra changelog generate`.

## [3.2.1] - 2026-11-30

### Fixed

- `githydra changelog generate` no longer dumps a raw GitPython error on a
  freshly initialized repository (unborn HEAD) — it now prints a clean
  "No commits found" message.
- **CI**: the test matrix now runs on `ubuntu-24.04`, because `ubuntu-latest`
  (26.04) no longer provides Python 3.9.
- **CI**: tests work on Python 3.9/3.10 again (`tomli` added for Python < 3.11).
- **Publish workflow**: `python-publish.yml` was invalid YAML from the start
  (zero-indentation heredoc lines inside a block scalar) — the workflow could
  never run and every tag push failed with zero jobs. Rewritten with a
  grep-based version check and validated.

## [3.2.0] - 2026-11-30

### Added

- `githydra doctor` — one-command health check for Git, the repository
  (identity, remotes, large files, `.gitignore`) and optional components.
- `githydra changelog generate` — generates a `CHANGELOG.md` grouped by
  conventional commit type (feat / fix / docs / ...), with `--output`,
  `--limit` and `--all` options.
- `githydra ignore` — full `.gitignore` management: `list`, `add`, `remove`
  and ready-made templates (`python`, `node`, `java`, `vscode`, `jetbrains`,
  `macos`, `windows`, `linux`).
- Optional dependency extras: `pip install githydra[web]` (dashboard) and
  `pip install githydra[ai]` (Gemini helpers), plus a `dev` extra.
- This CHANGELOG.md, SECURITY.md, CODE_OF_CONDUCT.md, CONTRIBUTING.md,
  llms.txt and an expanded bilingual documentation set (FAQ, troubleshooting,
  cheat sheet, web dashboard and AI guides).
- GitHub CI workflow (lint + tests on Python 3.9–3.12 + build check) and a
  robust PyPI publish workflow (`--skip-existing`, twine checks).
- Issue/PR templates and Dependabot configuration.

### Fixed

- **Critical**: the CLI crashed at startup with `ModuleNotFoundError: No
  module named 'google'` when the optional AI SDK was not installed —
  `githydra --version` itself failed on a clean `pip install githydra`.
  The AI SDK is now imported lazily and features degrade gracefully.
- **Critical**: the wrong optional dependency was declared
  (`google-generativeai` instead of `google-genai`), so the AI integration
  could never work as installed.
- `githydra web` did not ship the dashboard with the package and always
  failed when installed from PyPI; the web app now lives inside the
  package (`githydra/web/`) and is included in the wheel and sdist.
- `githydra team workflow` crashed with `NameError: create_colorful_list`
  (missing import).
- Version numbers were inconsistent (banner 3.0.0, CLI 3.0.0, package 3.1.0);
  every place now uses `githydra.__version__`.
- The interactive menu could not open the Templates category (the `h` key
  was missing from the accepted choices).
- Removed 112 committed `__pycache__` files and added a proper
  `.gitignore`; `requirements.txt` contained the dependency list four
  times and was cleaned up.
- Various dead code and unused imports removed (ruff clean).

### Security

- The web dashboard now binds to **127.0.0.1** by default instead of
  `0.0.0.0`, and debug mode is **off** by default (the Werkzeug debugger
  allows remote code execution and must never run on an exposed server).
- Optional token authentication for the dashboard API: setting
  `GITHYDRA_WEB_TOKEN` requires every `/api/*` request to authenticate
  (header `X-GitHydra-Token` or `?token=`).
- AI features stay completely off unless you install the extra and set
  `GEMINI_API_KEY`.

### Changed

- Modern packaging: `setup.py` replaced by `pyproject.toml` (PEP 621)
  with correct maintainer metadata.
- Publisher/maintainer metadata updated to
  Abdulaziz Mohammed Alqudimi `<abodx1234freey@gmail.com>` everywhere.

## [3.1.0] - 2025-10-06

- Analytics, team collaboration and cloud integration commands.
- Template management for new projects.
- Arabic documentation set.

## [3.0.0] - 2025

- Major rewrite with Rich terminal UI, 33 command groups.

## [1.0.0] - 2025

- First public release: core Git operations.
