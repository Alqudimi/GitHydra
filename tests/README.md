# Test Suites

This directory contains automated tests for GitHydra.

## Running the tests

```bash
pip install pytest
pytest tests/ -v          # verbose run of all suites
pytest tests/test_git_helper.py -v  # git_helper module only
```

## Suites

| File | Coverage |
|------|----------|
| `test_git_helper.py` | `githydra/src/utils/git_helper.py` — repository detection, file states (modified/staged/untracked), branches, remotes, commit history, `safe_git_operation` error paths, and branch-name/commit-message validation. All tests use real temporary Git repositories (no mocking of Git internals). |

To add new suites, follow the same pattern: a real temp repo via `git.Repo.init`, a `fresh_repo`-style fixture, and one class per function family.
