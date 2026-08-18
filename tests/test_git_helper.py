"""Unit tests for githydra.src.utils.git_helper

Comprehensive coverage of the git_helper module using real temporary Git
repositories (no mocking of Git internals). Covers repository detection,
file states (staged / unstaged / untracked), branches, remotes, commit
history, validation rules, safe-operation fallbacks and error paths.

Run with: pytest tests/test_git_helper.py
"""

import os
import stat
import tempfile
from pathlib import Path

import git
import pytest

from githydra.src.utils import git_helper


@pytest.fixture
def fresh_repo(tmp_path: Path) -> git.Repo:
    """A clean initialized repository with one commit and a tracked file."""
    repo = git.Repo.init(str(tmp_path / "repo"))
    file_path = Path(repo.working_dir) / "hello.txt"
    file_path.write_text("hello\n")
    repo.index.add(["hello.txt"])
    repo.index.commit("initial commit")
    return repo


@pytest.fixture
def workdir(fresh_repo: git.Repo) -> Path:
    return Path(fresh_repo.working_dir)


# ---------------------------------------------------------------------------
# get_repo / is_git_repo
# ---------------------------------------------------------------------------


class TestGetRepo:
    def test_returns_repo_for_valid_path(self, workdir: Path):
        repo = git_helper.get_repo(str(workdir))
        assert repo is not None
        assert isinstance(repo, git.Repo)

    def test_returns_repo_from_subdirectory(self, workdir: Path):
        sub = workdir / "deep" / "nested"
        sub.mkdir(parents=True)
        repo = git_helper.get_repo(str(sub))
        assert repo is not None  # search_parent_directories finds the repo

    def test_returns_none_for_non_repo_directory(self, tmp_path: Path):
        assert git_helper.get_repo(str(tmp_path)) is None

    def test_returns_none_for_missing_path(self):
        assert git_helper.get_repo("/no-such-path-xyz-123") is None

    def test_file_path_resolves_to_parent_repo(self, workdir: Path):
        """get_repo uses search_parent_directories, so a path inside a repo
        (even a file path) still resolves to that repository."""
        repo = git_helper.get_repo(str(workdir / "hello.txt"))
        assert repo is not None

    def test_returns_none_for_truly_missing_root(self):
        """A path whose ancestors are all outside any repo returns None."""
        with tempfile.TemporaryDirectory() as td:
            assert git_helper.get_repo(os.path.join(td, "absent", "x")) is None

    def test_inaccessible_directory_returns_none(self, workdir: Path):
        if os.name == "nt":
            pytest.skip("chmod-based permission test is Unix-specific")
        # An unprivileged user outside the tree cannot reach the directory at
        # all; simulating that for the current user means dropping read AND
        # execute bits on the *parent* so traversal itself fails.
        repo_dir = Path(workdir) / "locked"
        repo_dir.mkdir()
        git.Repo.init(str(repo_dir))
        parent = repo_dir.parent
        repo_dir.chmod(stat.S_IRUSR)  # no traversal
        parent.chmod(stat.S_IRUSR)  # no child lookup from parent
        try:
            assert git_helper.get_repo(str(repo_dir)) is None
        finally:
            parent.chmod(stat.S_IRWXU)
            repo_dir.chmod(stat.S_IRWXU)


class TestIsGitRepo:
    def test_true_for_valid_repo(self, workdir: Path):
        assert git_helper.is_git_repo(str(workdir)) is True

    def test_false_for_non_repo(self, tmp_path: Path):
        assert git_helper.is_git_repo(str(tmp_path)) is False

    def test_false_for_missing_path(self):
        assert git_helper.is_git_repo("/no-such-path-xyz-123") is False

    def test_file_inside_repo_is_recognized(self, workdir: Path):
        """is_git_repo also searches parent directories, so a file located
        inside a repository is recognized as belonging to one."""
        assert git_helper.is_git_repo(str(workdir / "hello.txt")) is True

    def test_false_for_file_outside_any_repo(self, tmp_path: Path):
        assert git_helper.is_git_repo(str(tmp_path / "some_file.txt")) is False


# ---------------------------------------------------------------------------
# File states: modified / staged / untracked
# ---------------------------------------------------------------------------


class TestModifiedFiles:
    def test_empty_right_after_commit(self, fresh_repo: git.Repo):
        assert git_helper.get_modified_files(fresh_repo) == []

    def test_detects_unstaged_modification(self, fresh_repo: git.Repo):
        workdir = Path(fresh_repo.working_dir)
        (workdir / "hello.txt").write_text("changed\n")
        assert git_helper.get_modified_files(fresh_repo) == ["hello.txt"]

    def test_excludes_staged_but_not_yet_modified(self, fresh_repo: git.Repo):
        """A file that is staged but has no further unstaged changes is not
        reported as an unstaged modification."""
        workdir = Path(fresh_repo.working_dir)
        (workdir / "new.txt").write_text("new\n")
        fresh_repo.index.add(["new.txt"])
        assert "new.txt" not in git_helper.get_modified_files(fresh_repo)

    def test_multiple_modified_files(self, fresh_repo: git.Repo):
        """get_modified_files reports unstaged changes to tracked files.
        Untracked files are reported by get_untracked_files instead."""
        workdir = Path(fresh_repo.working_dir)
        # track a.txt and b.txt first so their changes are modifications
        (workdir / "a.txt").write_text("a\n")
        (workdir / "b.txt").write_text("b\n")
        fresh_repo.index.add(["a.txt", "b.txt"])
        fresh_repo.index.commit("add a and b")
        (workdir / "a.txt").write_text("a v2\n")
        (workdir / "b.txt").write_text("b v2\n")
        assert sorted(git_helper.get_modified_files(fresh_repo)) == ["a.txt", "b.txt"]

    def test_untracked_not_reported_as_modified(self, fresh_repo: git.Repo):
        workdir = Path(fresh_repo.working_dir)
        (workdir / "new.txt").write_text("new\n")
        assert git_helper.get_modified_files(fresh_repo) == []
        assert git_helper.get_untracked_files(fresh_repo) == ["new.txt"]


class TestUntrackedFiles:
    def test_empty_in_clean_repo(self, fresh_repo: git.Repo):
        assert git_helper.get_untracked_files(fresh_repo) == []

    def test_detects_new_untracked_file(self, fresh_repo: git.Repo):
        workdir = Path(fresh_repo.working_dir)
        (workdir / "secret.txt").write_text("untracked\n")
        assert git_helper.get_untracked_files(fresh_repo) == ["secret.txt"]

    def test_tracks_multiple_untracked_files(self, fresh_repo: git.Repo):
        workdir = Path(fresh_repo.working_dir)
        (workdir / "x.txt").write_text("x\n")
        (workdir / "y.txt").write_text("y\n")
        assert sorted(git_helper.get_untracked_files(fresh_repo)) == ["x.txt", "y.txt"]


class TestStagedFiles:
    def test_empty_right_after_commit(self, fresh_repo: git.Repo):
        assert git_helper.get_staged_files(fresh_repo) == []

    def test_detects_staged_new_file(self, fresh_repo: git.Repo):
        workdir = Path(fresh_repo.working_dir)
        (workdir / "staged.txt").write_text("staged\n")
        fresh_repo.index.add(["staged.txt"])
        assert git_helper.get_staged_files(fresh_repo) == ["staged.txt"]

    def test_detects_staged_modification(self, fresh_repo: git.Repo):
        workdir = Path(fresh_repo.working_dir)
        (workdir / "hello.txt").write_text("v2\n")
        fresh_repo.index.add(["hello.txt"])
        assert git_helper.get_staged_files(fresh_repo) == ["hello.txt"]

    def test_cleared_after_commit(self, fresh_repo: git.Repo):
        workdir = Path(fresh_repo.working_dir)
        (workdir / "s.txt").write_text("s\n")
        fresh_repo.index.add(["s.txt"])
        fresh_repo.index.commit("add s")
        assert git_helper.get_staged_files(fresh_repo) == []


# ---------------------------------------------------------------------------
# Branches and remotes
# ---------------------------------------------------------------------------


class TestBranchList:
    def test_current_branch_is_marked(self, fresh_repo: git.Repo):
        branches = git_helper.get_branch_list(fresh_repo)
        current = fresh_repo.active_branch.name
        assert (current, True) in branches

    def test_extra_branches_are_not_current(self, fresh_repo: git.Repo):
        workdir = Path(fresh_repo.working_dir)
        (workdir / "feature.txt").write_text("f\n")
        fresh_repo.index.add(["feature.txt"])
        fresh_repo.index.commit("feature work")
        fresh_repo.create_head("feature-x")
        names = {name for name, _ in git_helper.get_branch_list(fresh_repo)}
        assert "feature-x" in names

    def test_empty_repo_initial_state(self, tmp_path: Path):
        """A brand-new repo without any commit still returns a list
        (possibly empty depending on GitPython version internals)."""
        repo = git.Repo.init(str(tmp_path / "bare_init"))
        result = git_helper.get_branch_list(repo)
        assert isinstance(result, list)


class TestRemoteList:
    def test_no_remotes_in_fresh_repo(self, fresh_repo: git.Repo):
        assert git_helper.get_remote_list(fresh_repo) == []

    def test_lists_remote_with_url(self, fresh_repo: git.Repo, tmp_path: Path):
        # Use a local bare repo as a remote so the URL is deterministic
        bare = git.Repo.init(str(tmp_path / "upstream.git"), bare=True)
        fresh_repo.create_remote("origin", str(bare.working_dir))
        remotes = git_helper.get_remote_list(fresh_repo)
        assert remotes == [("origin", str(bare.working_dir))]

    def test_multiple_remotes(self, fresh_repo: git.Repo, tmp_path: Path):
        a = git.Repo.init(str(tmp_path / "a.git"), bare=True)
        b = git.Repo.init(str(tmp_path / "b.git"), bare=True)
        fresh_repo.create_remote("origin", str(a.working_dir))
        fresh_repo.create_remote("backup", str(b.working_dir))
        remotes = git_helper.get_remote_list(fresh_repo)
        assert len(remotes) == 2
        assert {name for name, _ in remotes} == {"origin", "backup"}


# ---------------------------------------------------------------------------
# Commit history
# ---------------------------------------------------------------------------


class TestCommitHistory:
    def test_default_max_count(self, fresh_repo: git.Repo):
        history = git_helper.get_commit_history(fresh_repo)
        assert len(history) == 1

    def test_history_records_shape(self, fresh_repo: git.Repo):
        record = git_helper.get_commit_history(fresh_repo, max_count=1)[0]
        assert set(record) >= {"hash", "author", "date", "message"}
        assert len(record["hash"]) == 7
        assert record["message"] == "initial commit"
        # date uses the strftime format defined in git_helper ('%Y-%m-%d %H:%M:%S')
        assert record["date"][:4].isdigit() and ":" in record["date"]

    def test_max_count_limits_results(self, fresh_repo: git.Repo):
        workdir = Path(fresh_repo.working_dir)
        for i in range(5):
            file_path = workdir / f"n{i}.txt"
            file_path.write_text(f"{i}\n")
            fresh_repo.index.add([str(file_path)])
            fresh_repo.index.commit(f"commit {i}")
        assert len(git_helper.get_commit_history(fresh_repo, max_count=3)) == 3

    def test_empty_repository(self, tmp_path: Path):
        repo = git.Repo.init(str(tmp_path / "empty"))
        assert git_helper.get_commit_history(repo) == []

    def test_order_is_descending(self, fresh_repo: git.Repo):
        workdir = Path(fresh_repo.working_dir)
        (workdir / "z.txt").write_text("z\n")
        fresh_repo.index.add(["z.txt"])
        fresh_repo.index.commit("second commit")
        history = git_helper.get_commit_history(fresh_repo, max_count=10)
        assert history[0]["message"] == "second commit"


# ---------------------------------------------------------------------------
# safe_git_operation
# ---------------------------------------------------------------------------


class TestSafeGitOperation:
    def test_returns_operation_result(self, fresh_repo: git.Repo):
        result = git_helper.safe_git_operation(
            lambda: len(git_helper.get_branch_list(fresh_repo))
        )
        assert result == 1

    def test_returns_none_on_git_failure(self):
        result = git_helper.safe_git_operation(
            lambda: (_ for _ in ()).throw(
                git.exc.GitCommandError("fetch", 128, "stderr", "error")
            )
        )
        assert result is None

    def test_returns_none_on_permission_error(self):
        result = git_helper.safe_git_operation(
            lambda: (_ for _ in ()).throw(PermissionError("denied"))
        )
        assert result is None

    def test_returns_none_on_os_error(self):
        result = git_helper.safe_git_operation(
            lambda: (_ for _ in ()).throw(OSError("io"))
        )
        assert result is None

    def test_returns_none_on_generic_exception(self):
        result = git_helper.safe_git_operation(
            lambda: (_ for _ in ()).throw(RuntimeError("boom"))
        )
        assert result is None

    def test_passes_kwargs_to_operation(self):
        def op(value=0):
            return value * 2

        assert git_helper.safe_git_operation(op, value=21) == 42


# ---------------------------------------------------------------------------
# Validation rules
# ---------------------------------------------------------------------------


class TestValidateBranchName:
    @pytest.mark.parametrize(
        "name",
        ["main", "feature/login-page", "fix/123", "v1.0.0", "my_branch"],
    )
    def test_valid_names(self, name: str):
        assert git_helper.validate_branch_name(name) is True

    @pytest.mark.parametrize(
        "name",
        [
            "",  # empty
            "..",  # double dot
            "has~tilde",  # tilde
            "has^caret",  # caret
            "has:colon",  # colon
            "has?question",  # question mark
            "has*star",  # asterisk
            "has[bracket",  # bracket
            "has\\backslash",  # backslash
            "has space",  # space
            "/leading-slash",  # starts with /
            "trailing-slash/",  # ends with /
            ".hidden",  # starts with dot
            "trailing.",  # ends with dot
        ],
    )
    def test_invalid_names(self, name: str):
        assert git_helper.validate_branch_name(name) is False


class TestValidateCommitMessage:
    def test_valid_message(self):
        valid, error = git_helper.validate_commit_message("feat: add tests")
        assert valid is True
        assert error == ""

    def test_empty_message(self):
        valid, error = git_helper.validate_commit_message("")
        assert valid is False
        assert error != ""

    def test_whitespace_only(self):
        valid, _ = git_helper.validate_commit_message("   ")
        assert valid is False

    def test_too_short(self):
        valid, error = git_helper.validate_commit_message("ok")
        assert valid is False
        assert "short" in error.lower()

    def test_multiline_uses_first_line(self):
        valid, _ = git_helper.validate_commit_message("short message\nlong body")
        assert valid is True
