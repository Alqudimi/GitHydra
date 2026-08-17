"""
Extended unit tests for githydra.src.utils.git_helper.

Covers error-handling paths and edge cases missed by the original
test suite (lines 24-33, 50-51, 65-73, 87-92, 106-118, 134-139,
143-146, 166-173, 198-209, 230-239 of git_helper.py).
"""
import os
import shutil
import tempfile
import unittest
from unittest.mock import MagicMock, PropertyMock, patch

import git
from git.exc import BadName, GitCommandError

from githydra.src.utils.git_helper import (
    get_branch_list,
    get_commit_history,
    get_modified_files,
    get_remote_list,
    get_repo,
    get_staged_files,
    get_untracked_files,
    is_git_repo,
    safe_git_operation,
)


class TestGetRepoErrorPaths(unittest.TestCase):
    """Exercise the error-handling branches of get_repo."""

    @patch("githydra.src.utils.git_helper.console")
    @patch("githydra.src.utils.git_helper.print_error")
    @patch("git.Repo", side_effect=git.NoSuchPathError)
    def test_get_repo_missing_path(self, mock_repo, mock_print_error, mock_console):
        result = get_repo("/nonexistent/path")
        self.assertIsNone(result)
        mock_print_error.assert_called_once()
        mock_console.print_exception.assert_not_called()

    @patch("githydra.src.utils.git_helper.console")
    @patch("githydra.src.utils.git_helper.print_error")
    @patch("git.Repo", side_effect=PermissionError)
    def test_get_repo_permission_error(self, mock_repo, mock_print_error, mock_console):
        result = get_repo("/restricted")
        self.assertIsNone(result)
        mock_print_error.assert_called_once()
        mock_console.print_exception.assert_not_called()

    @patch("githydra.src.utils.git_helper.console")
    @patch("githydra.src.utils.git_helper.print_error")
    @patch("git.Repo", side_effect=RuntimeError("unexpected"))
    def test_get_repo_generic_exception(self, mock_repo, mock_print_error, mock_console):
        result = get_repo(".")
        self.assertIsNone(result)
        mock_print_error.assert_called_once()
        mock_console.print_exception.assert_called_once()


class TestIsGitRepoEdgeCases(unittest.TestCase):
    """Cover the remaining branches of is_git_repo."""

    @patch("githydra.src.utils.git_helper.console")
    @patch("githydra.src.utils.git_helper.print_error")
    @patch("git.Repo", side_effect=RuntimeError("unexpected"))
    def test_is_git_repo_generic_exception(self, mock_repo, mock_print_error, mock_console):
        self.assertFalse(is_git_repo("."))
        mock_print_error.assert_not_called()
        mock_console.print_exception.assert_not_called()


class TestModifiedFilesErrorPaths(unittest.TestCase):
    """Cover GitCommandError / AttributeError / generic paths in get_modified_files."""

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_modified_files_git_command_error(self, mock_print_warning):
        repo = MagicMock()
        repo.index.diff.side_effect = GitCommandError("status", 1, "error")
        self.assertEqual(get_modified_files(repo), [])
        mock_print_warning.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_modified_files_attribute_error(self, mock_print_warning):
        repo = MagicMock()
        repo.index.diff.side_effect = AttributeError("broken")
        self.assertEqual(get_modified_files(repo), [])
        mock_print_warning.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_modified_files_generic_exception(self, mock_print_warning):
        repo = MagicMock()
        repo.index.diff.side_effect = RuntimeError("boom")
        self.assertEqual(get_modified_files(repo), [])
        mock_print_warning.assert_called_once()


class TestUntrackedFilesErrorPaths(unittest.TestCase):
    """Cover error branches of get_untracked_files."""

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_untracked_files_git_command_error(self, mock_print_warning):
        repo = MagicMock()
        type(repo).untracked_files = PropertyMock(
            side_effect=GitCommandError("ls-files", 1, "err")
        )
        self.assertEqual(get_untracked_files(repo), [])
        mock_print_warning.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_untracked_files_generic_exception(self, mock_print_warning):
        repo = MagicMock()
        type(repo).untracked_files = PropertyMock(side_effect=RuntimeError("boom"))
        self.assertEqual(get_untracked_files(repo), [])
        mock_print_warning.assert_called_once()


class PropertyRaising:
    """Descriptor whose property raises the given exception on access."""

    def __init__(self, exc):
        self.exc = exc

    def __get__(self, instance, owner):
        raise self.exc





class TestStagedFilesErrorPaths(unittest.TestCase):
    """Cover the full staged-files fallback logic and its error paths."""

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_staged_files_git_command_error_fallback(self, mock_print_warning):
        repo = MagicMock()
        repo.index.diff.side_effect = GitCommandError("diff", 1, "err")
        repo.index.entries = {("file.txt", 0, 0): MagicMock(), ("other.txt", 0, 0): MagicMock()}
        result = get_staged_files(repo)
        self.assertEqual(sorted(result), ["file.txt", "other.txt"])

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_staged_files_git_command_error_fallback_bad_name(self, mock_print_warning):
        repo = MagicMock()
        repo.index.diff.side_effect = BadName("HEAD")
        repo.index.entries = {("file.txt", 0, 0): MagicMock()}
        self.assertEqual(get_staged_files(repo), ["file.txt"])

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_staged_files_fallback_attribute_error(self, mock_print_warning):
        repo = MagicMock()
        repo.index.diff.side_effect = GitCommandError("diff", 1, "err")
        del repo.index.entries
        repo.index.configure_mock(spec=["diff"])  # no .entries attribute
        self.assertEqual(get_staged_files(repo), [])

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_staged_files_fallback_generic_exception(self, mock_print_warning):
        repo = MagicMock()
        repo.index.diff.side_effect = GitCommandError("diff", 1, "err")

        @property
        def broken_entries(self):
            raise RuntimeError("entries broken")

        repo.index.__class__.entries = broken_entries
        try:
            self.assertEqual(get_staged_files(repo), [])
        finally:
            del repo.index.__class__.entries

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_staged_files_attribute_error(self, mock_print_warning):
        repo = MagicMock()
        repo.index.diff.side_effect = AttributeError("no index")
        self.assertEqual(get_staged_files(repo), [])
        mock_print_warning.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_staged_files_generic_exception(self, mock_print_warning):
        repo = MagicMock()
        repo.index.diff.side_effect = RuntimeError("boom")
        self.assertEqual(get_staged_files(repo), [])
        mock_print_warning.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_staged_files_empty_diff(self, mock_print_warning):
        repo = MagicMock()
        item = MagicMock()
        item.a_path = None  # items without a_path are filtered out
        repo.index.diff.return_value = [item]
        self.assertEqual(get_staged_files(repo), [])


class TestBranchListErrorPaths(unittest.TestCase):
    """Cover the typed/HEAD-detached branches of get_branch_list."""

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_branch_list_detached_head(self, mock_print_warning):
        repo = MagicMock()
        type(repo).active_branch = PropertyMock(side_effect=TypeError())
        b = MagicMock()
        b.name = "main"
        repo.branches = [b]
        result = get_branch_list(repo)
        self.assertEqual(result, [("main", False)])
        mock_print_warning.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_branch_list_active_branch_git_command_error(self, mock_print_warning):
        repo = MagicMock()
        type(repo).active_branch = PropertyMock(side_effect=GitCommandError("symref", 1, "err"))
        b = MagicMock()
        b.name = "feature"
        repo.branches = [b]
        result = get_branch_list(repo)
        self.assertEqual(result, [("feature", False)])

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_branch_list_git_command_error(self, mock_print_warning):
        repo = MagicMock()
        type(repo).branches = PropertyMock(side_effect=GitCommandError("for-each-ref", 1, "err"))
        result = get_branch_list(repo)
        self.assertEqual(result, [])
        mock_print_warning.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_branch_list_generic_exception(self, mock_print_warning):
        repo = MagicMock()
        type(repo).branches = PropertyMock(side_effect=RuntimeError("boom"))
        result = get_branch_list(repo)
        self.assertEqual(result, [])
        mock_print_warning.assert_called_once()


class _ActiveBranch:
    """Fake active_branch that raises the given exception on .name access."""

    def __init__(self, exc):
        self._exc = exc

    @property
    def name(self):
        raise self._exc


class _AttrRaising:
    """Fake attribute whose .name / .strftime / .strip access raises."""

    def __init__(self, exc):
        self._exc = exc

    @property
    def name(self):
        raise self._exc

    def strftime(self, fmt):
        raise self._exc

    def strip(self):
        raise self._exc

    def split(self, sep=None):
        raise self._exc


class _IterableRaising:
    """Fake iterable (branches / remotes) that raises on iteration."""

    def __init__(self, exc):
        self._exc = exc

    def __iter__(self):
        raise self._exc


class TestRemoteListErrorPaths(unittest.TestCase):
    """Cover remote-list edge cases."""

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_remote_list_git_command_error(self, mock_print_warning):
        repo = MagicMock()
        type(repo).remotes = PropertyMock(side_effect=GitCommandError("remote", 1, "err"))
        self.assertEqual(get_remote_list(repo), [])
        mock_print_warning.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_remote_list_generic_exception(self, mock_print_warning):
        repo = MagicMock()
        type(repo).remotes = PropertyMock(side_effect=RuntimeError("boom"))
        self.assertEqual(get_remote_list(repo), [])
        mock_print_warning.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_remote_list_empty_urls(self, mock_print_warning):
        repo = MagicMock()
        remote = MagicMock()
        remote.name = "origin"
        remote.urls = []  # triggers IndexError fallback path
        repo.remotes = [remote]
        self.assertEqual(get_remote_list(repo), [("origin", "")])

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_remote_list_urls_iteration_error(self, mock_print_warning):
        repo = MagicMock()
        remote = MagicMock()
        remote.name = "origin"
        remote.urls = _IterableRaising(RuntimeError("urls"))
        repo.remotes = [remote]
        self.assertEqual(get_remote_list(repo), [("origin", "unknown")])


class TestCommitHistoryErrorPaths(unittest.TestCase):
    """Cover commit-processing error branches."""

    def test_get_commit_history_attribute_error_per_commit(self):
        """Per-commit AttributeError is caught and the commit is skipped."""
        with patch("githydra.src.utils.git_helper.print_warning") as mock_warn:
            repo = MagicMock()
            bad_commit = MagicMock()
            bad_commit.hexsha = "abcdef1234567890"
            bad_commit.author = _AttrRaising(AttributeError("no author"))
            bad_commit.committed_datetime = _AttrRaising(AttributeError("no date"))
            bad_commit.message = _AttrRaising(AttributeError("no msg"))
            repo.iter_commits.return_value = [bad_commit]
            self.assertEqual(get_commit_history(repo, max_count=1), [])
            mock_warn.assert_called_once()

    def test_get_commit_history_generic_error_per_commit(self):
        """Per-commit generic Exception is caught and the commit is skipped."""
        with patch("githydra.src.utils.git_helper.print_warning") as mock_warn:
            repo = MagicMock()
            bad_commit = MagicMock()
            bad_commit.hexsha = "abcdef1234567890"
            bad_commit.author = _AttrRaising(RuntimeError("boom"))
            bad_commit.committed_datetime = _AttrRaising(RuntimeError("boom"))
            bad_commit.message = _AttrRaising(RuntimeError("boom"))
            repo.iter_commits.return_value = [bad_commit]
            self.assertEqual(get_commit_history(repo, max_count=1), [])
            mock_warn.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_commit_history_git_command_error(self, mock_print_warning):
        repo = MagicMock()
        repo.iter_commits.side_effect = GitCommandError("log", 1, "err")
        self.assertEqual(get_commit_history(repo, max_count=5), [])
        mock_print_warning.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_commit_history_value_error(self, mock_print_warning):
        repo = MagicMock()
        repo.iter_commits.side_effect = ValueError("bad max_count")
        self.assertEqual(get_commit_history(repo, max_count=-1), [])
        mock_print_warning.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_commit_history_generic_exception(self, mock_print_warning):
        repo = MagicMock()
        repo.iter_commits.side_effect = RuntimeError("boom")
        self.assertEqual(get_commit_history(repo, max_count=5), [])
        mock_print_warning.assert_called_once()


class TestSafeGitOperationErrorPaths(unittest.TestCase):
    """Cover PermissionError / OSError / generic branches of safe_git_operation."""

    def test_safe_git_operation_permission_error(self):
        """PermissionError is caught and printed with a clear message."""
        with patch("githydra.src.utils.git_helper.print_error") as mock_err, \
             patch("githydra.src.utils.git_helper.console") as mock_console:
            op = MagicMock(side_effect=PermissionError("denied"))
            result = safe_git_operation(op, error_message="push failed")
            self.assertIsNone(result)
            mock_err.assert_called_once()
            self.assertIn("Permission denied", mock_err.call_args[0][0])
            mock_console.print_exception.assert_not_called()

    def test_safe_git_operation_os_error(self):
        """OSError is caught and printed as a file-system error."""
        with patch("githydra.src.utils.git_helper.print_error") as mock_err, \
             patch("githydra.src.utils.git_helper.console") as mock_console:
            op = MagicMock(side_effect=OSError("disk full"))
            result = safe_git_operation(op)
            self.assertIsNone(result)
            mock_err.assert_called_once()
            self.assertIn("File system error", mock_err.call_args[0][0])
            mock_console.print_exception.assert_not_called()

    def test_safe_git_operation_generic_exception(self):
        """Generic Exception prints the message and dumps the traceback."""
        with patch("githydra.src.utils.git_helper.print_error") as mock_err, \
             patch("githydra.src.utils.git_helper.console") as mock_console:
            op = MagicMock(side_effect=RuntimeError("boom"))
            result = safe_git_operation(op)
            self.assertIsNone(result)
            mock_err.assert_called_once()
            mock_console.print_exception.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_error")
    def test_safe_git_operation_passes_kwargs(self, mock_print_error):
        op = MagicMock(return_value=42)
        result = safe_git_operation(op, error_message="op", x=1, y=2)
        self.assertEqual(result, 42)
        op.assert_called_once_with(x=1, y=2)


class TestWithRealRepository(unittest.TestCase):
    """Integration-style tests using a real temporary git repository.

    Verifies the happy paths end-to-end with real GitPython objects
    (repo, branches, remotes, commits) instead of mocks.
    """

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.repo_path = os.path.join(self.tmpdir, "repo")
        os.makedirs(self.repo_path)
        self.repo = git.Repo.init(self.repo_path)
        # create an initial commit (required so branches/HEAD are valid)
        file_path = os.path.join(self.repo_path, "file.txt")
        with open(file_path, "w") as f:
            f.write("content\n")
        self.repo.index.add(["file.txt"])
        self.repo.index.commit(
            "Initial commit",
            author=git.Actor("Test Author", "test@example.com"),
            committer=git.Actor("Test Author", "test@example.com"),
        )
        self.repo.create_head("feature")

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_get_repo_real_path(self):
        repo = get_repo(self.repo_path)
        self.assertIsInstance(repo, git.Repo)

    def test_is_git_repo_real(self):
        self.assertTrue(is_git_repo(self.repo_path))
        self.assertFalse(is_git_repo(self.tmpdir))

    def test_get_modified_files_real(self):
        file_path = os.path.join(self.repo_path, "file.txt")
        with open(file_path, "w") as f:
            f.write("modified content\n")
        modified = get_modified_files(self.repo)
        self.assertIn("file.txt", modified)

    def test_get_untracked_files_real(self):
        new_file = os.path.join(self.repo_path, "new.txt")
        with open(new_file, "w") as f:
            f.write("new\n")
        untracked = get_untracked_files(self.repo)
        self.assertIn("new.txt", untracked)

    def test_get_staged_files_real(self):
        file_path = os.path.join(self.repo_path, "file.txt")
        with open(file_path, "w") as f:
            f.write("staged content\n")
        self.repo.index.add(["file.txt"])
        staged = get_staged_files(self.repo)
        self.assertIn("file.txt", staged)

    def test_get_branch_list_real(self):
        branches = get_branch_list(self.repo)
        names = [name for name, _ in branches]
        self.assertIn("master", names)
        mapping = dict(branches)
        # HEAD is on master, so master must be marked as current
        self.assertTrue(mapping.get("master"))
        # checkout feature to make it current
        self.repo.heads.feature.checkout()
        branches = get_branch_list(self.repo)
        mapping = dict(branches)
        self.assertTrue(mapping.get("feature"))
        self.assertFalse(mapping.get("master"))

    def test_get_remote_list_real_no_remotes(self):
        self.assertEqual(get_remote_list(self.repo), [])

    def test_get_remote_list_real_with_remote(self):
        self.repo.create_remote("origin", "https://github.com/user/repo.git")
        remotes = get_remote_list(self.repo)
        self.assertEqual(remotes, [("origin", "https://github.com/user/repo.git")])

    def test_get_commit_history_real(self):
        history = get_commit_history(self.repo, max_count=10)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["hash"], self.repo.head.commit.hexsha[:7])
        self.assertEqual(history[0]["author"], "Test Author")
        self.assertEqual(history[0]["message"], "Initial commit")

    def test_safe_git_operation_real(self):
        result = safe_git_operation(self.repo.git.status, porcelain=True)
        self.assertIsInstance(result, str)

    def test_get_repo_not_a_repo(self):
        self.assertIsNone(get_repo(self.tmpdir))


class TestValidateBranchNameFullMatrix(unittest.TestCase):
    """Cover every invalid character class and boundary in validate_branch_name."""

    def test_validate_branch_name_each_invalid_char(self):
        from githydra.src.utils.git_helper import validate_branch_name
        # exercise each entry of the invalid_chars list individually
        for char in ['..', '~', '^', ':', '?', '*', '[', '\\', ' ']:
            self.assertFalse(
                validate_branch_name(f"a{char}b"),
                f"expected False for char {char!r}",
            )
        # boundary cases for slash / dot checks
        self.assertFalse(validate_branch_name("/x"))
        self.assertFalse(validate_branch_name("x/"))
        self.assertFalse(validate_branch_name("/"))
        self.assertFalse(validate_branch_name(".x"))
        self.assertFalse(validate_branch_name("x."))
        self.assertFalse(validate_branch_name("."))
        # valid names
        self.assertTrue(validate_branch_name("fix/issue-1"))
        self.assertTrue(validate_branch_name("a.b"))  # single dots ok

    def test_validate_commit_message_whitespace_only(self):
        from githydra.src.utils.git_helper import validate_commit_message
        is_valid, msg = validate_commit_message("   ")
        self.assertFalse(is_valid)
        self.assertEqual(msg, "Commit message cannot be empty")


class TestBranchListCurrentBranchExceptions(unittest.TestCase):
    """Cover the remaining active_branch exception branches (lines 134-146)."""

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_branch_list_active_branch_type_error(self, mock_print_warning):
        """TypeError on active_branch.name falls back to current=None."""
        repo = MagicMock()
        type(repo).active_branch = PropertyMock(side_effect=TypeError())
        type(repo).branches = PropertyMock(side_effect=GitCommandError("for-each-ref", 1, "err"))
        # branches failing overrides; test TypeError path via a repo where
        # active_branch raises TypeError and branches iteration succeeds
        branch = MagicMock()
        branch.name = "main"
        repo2 = MagicMock()
        type(repo2).active_branch = PropertyMock(side_effect=TypeError())
        repo2.branches = [branch]
        result = get_branch_list(repo2)
        self.assertEqual(result, [("main", False)])
        mock_print_warning.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_branch_list_active_branch_generic_exception(self, mock_print_warning):
        """Generic Exception on active_branch.name falls back to current=None."""
        repo = MagicMock()
        type(repo).active_branch = PropertyMock(side_effect=RuntimeError("boom"))
        branch = MagicMock()
        branch.name = "develop"
        repo.branches = [branch]
        result = get_branch_list(repo)
        self.assertEqual(result, [("develop", False)])


class TestRemoteListIndexErrorPath(unittest.TestCase):
    """Cover the IndexError fallback when list(urls)[0] fails (line 166-167)."""

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_remote_list_url_index_error(self, mock_print_warning):
        """list(urls)[0] raising IndexError yields empty url."""
        repo = MagicMock()
        remote = MagicMock()
        remote.name = "origin"
        # remote.urls evaluates truthy but list()[0] fails:
        # simulate via a custom object whose list() is empty but truthy
        class FalsyList(list):
            def __bool__(self):
                return True

        remote.urls = FalsyList()
        repo.remotes = [remote]
        self.assertEqual(get_remote_list(repo), [("origin", "")])
        mock_print_warning.assert_not_called()


if __name__ == "__main__":
    unittest.main()
