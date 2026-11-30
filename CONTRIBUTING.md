# Contributing to GitHydra / المساهمة في GitHydra

Thank you for your interest in improving GitHydra! This guide covers
everything you need to contribute code, documentation, or bug reports.

شكرًا لاهتمامك بتطوير GitHydra! يغطي هذا الدليل كل ما تحتاجه للمساهمة بالكود
أو التوثيق أو تقارير الأخطاء.

> The full Arabic contributor guide is available in
> [docs/CONTRIBUTING_AR.md](docs/CONTRIBUTING_AR.md).

## Ways to contribute / طرق المساهمة

- **Report bugs** — open an issue with the bug template.
- **Suggest features** — open an issue with the feature template.
- **Improve documentation** — docs live in `docs/` (Arabic) and this repo root.
- **Write tests** — more coverage is always welcome in `tests/`.
- **Fix issues** — look for issues labeled `good first issue`.

## Development setup / إعداد بيئة التطوير

```bash
# 1. Fork the repository, then:
git clone https://github.com/<your-username>/GitHydra.git
cd GitHydra

# 2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install with all development extras
pip install -e ".[dev,web,ai]"

# 4. Verify everything works
githydra --version
pytest tests/
```

## Before you submit / قبل الإرسال

Every pull request must pass these checks locally:

```bash
# Lint (must report: All checks passed!)
ruff check githydra/ tests/

# Tests (must all pass; 40+ tests)
pytest tests/ -v

# Package build sanity (optional but recommended)
pip install build twine
python -m build
twine check dist/*
```

The same checks run automatically in the CI workflow
([.github/workflows/ci.yml](.github/workflows/ci.yml)) on every push and
pull request.

## Pull request guidelines / إرشادات طلبات الدمج

1. Create a feature branch: `git checkout -b feat/my-feature`
   (use `fix/`, `docs/`, `test/` prefixes accordingly).
2. Make focused, small commits with clear messages.
3. Add or update tests for any behavior change.
4. Update documentation when user-facing behavior changes:
   - `README.md` (bilingual overview)
   - `docs/USER_GUIDE_AR.md` and `docs/API_REFERENCE_AR.md` (Arabic guides)
5. Fill in the pull request template completely.

## Project structure / بنية المشروع

```
githydra/
├── githydra/            # the Python package
│   ├── __main__.py      # CLI entry point (click group)
│   ├── templates.json   # project templates data
│   ├── src/
│   │   ├── commands/    # one module per command group
│   │   ├── ui/          # rich console helpers
│   │   ├── utils/       # git helpers
│   │   ├── analytics/   # reports and analytics
│   │   ├── ai_service.py# optional Gemini integration
│   │   └── logger.py     # logging to ~/.githydra/logs
│   └── web/             # optional Flask dashboard (extra: web)
├── tests/               # pytest test suite
├── docs/                # Arabic documentation
└── .github/workflows/   # CI + PyPI publish workflows
```

## Adding a new command / إضافة أمر جديد

1. Create `githydra/src/commands/<name>.py` with a click command/group.
2. Register it in `githydra/__main__.py`.
3. Add it to the interactive menu (`interactive.py`) if relevant.
4. Write tests in `tests/`.
5. Document it in `README.md`, `docs/USER_GUIDE_AR.md` and
   `docs/API_REFERENCE_AR.md`.

## Releasing / إصدار نسخة جديدة

Maintainers only (handled automatically by CI):

1. Bump `__version__` in `githydra/__init__.py` (and `tests/test_packaging.py`).
2. Update `CHANGELOG.md`.
3. Commit, tag `vX.Y.Z`, push the tag — the publish workflow builds and
   uploads to PyPI (the tag must equal `v` + package version).

## Contact / التواصل

- Issues: https://github.com/Alqudimi/GitHydra/issues
- Maintainer: Abdulaziz Mohammed Alqudimi — abodx1234freey@gmail.com
