import unittest
from unittest.mock import MagicMock, patch
import git
from githydra.src.utils.git_helper import (
    get_repo,
    is_git_repo,
    get_modified_files,
    get_untracked_files,
    get_staged_files,
    get_branch_list,
    get_remote_list,
    get_commit_history,
    safe_git_operation,
    validate_branch_name,
    validate_commit_message
)

class TestGitHelper(unittest.TestCase):

    @patch("githydra.src.utils.git_helper.print_error")
    @patch("git.Repo")
    def test_get_repo_success(self, mock_repo, mock_print_error):
        mock_repo.return_value = MagicMock()
        repo = get_repo(".")
        self.assertIsNotNone(repo)
        mock_repo.assert_called_once_with(".", search_parent_directories=True)
        mock_print_error.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_error")
    @patch("git.Repo", side_effect=git.InvalidGitRepositoryError)
    def test_get_repo_invalid_repo(self, mock_repo, mock_print_error):
        repo = get_repo(".")
        self.assertIsNone(repo)
        mock_print_error.assert_called_once()

    @patch("githydra.src.utils.git_helper.print_error")
    @patch("git.Repo")
    def test_is_git_repo_true(self, mock_repo, mock_print_error):
        mock_repo.return_value = MagicMock()
        self.assertTrue(is_git_repo("."))
        mock_print_error.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_error")
    @patch("git.Repo", side_effect=git.InvalidGitRepositoryError)
    def test_is_git_repo_false(self, mock_repo, mock_print_error):
        self.assertFalse(is_git_repo("."))
        mock_print_error.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_modified_files(self, mock_print_warning):
        mock_repo = MagicMock()
        mock_diff_item = MagicMock()
        mock_diff_item.a_path = "file1.txt"
        mock_repo.index.diff.return_value = [mock_diff_item]
        files = get_modified_files(mock_repo)
        self.assertEqual(files, ["file1.txt"])
        mock_print_warning.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_untracked_files(self, mock_print_warning):
        mock_repo = MagicMock()
        mock_repo.untracked_files = ["untracked.txt"]
        files = get_untracked_files(mock_repo)
        self.assertEqual(files, ["untracked.txt"])
        mock_print_warning.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_staged_files(self, mock_print_warning):
        mock_repo = MagicMock()
        mock_diff_item = MagicMock()
        mock_diff_item.a_path = "staged.txt"
        mock_repo.index.diff.return_value = [mock_diff_item]
        files = get_staged_files(mock_repo)
        self.assertEqual(files, ["staged.txt"])
        mock_print_warning.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_branch_list(self, mock_print_warning):
        mock_repo = MagicMock()
        mock_branch1 = MagicMock(name="main")
        mock_branch1.name = "main"
        mock_branch2 = MagicMock(name="feature")
        mock_branch2.name = "feature"
        mock_repo.branches = [mock_branch1, mock_branch2]
        mock_repo.active_branch.name = "main"
        branches = get_branch_list(mock_repo)
        self.assertEqual(branches, [("main", True), ("feature", False)])
        mock_print_warning.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_remote_list(self, mock_print_warning):
        mock_repo = MagicMock()
        mock_remote = MagicMock()
        mock_remote.name = "origin"
        mock_remote.urls = ["https://github.com/user/repo.git"]
        mock_repo.remotes = [mock_remote]
        remotes = get_remote_list(mock_repo)
        self.assertEqual(remotes, [("origin", "https://github.com/user/repo.git")])
        mock_print_warning.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_warning")
    def test_get_commit_history(self, mock_print_warning):
        mock_repo = MagicMock()
        mock_commit = MagicMock()
        mock_commit.hexsha = "abcdef1234567890"
        mock_commit.author.name = "Test Author"
        mock_commit.committed_datetime.strftime.return_value = "2023-01-01 12:00:00"
        mock_commit.message = "Test commit message\n"
        mock_repo.iter_commits.return_value = [mock_commit]
        history = get_commit_history(mock_repo, max_count=1)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["hash"], "abcdef1")
        self.assertEqual(history[0]["author"], "Test Author")
        mock_print_warning.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_error")
    def test_safe_git_operation_success(self, mock_print_error):
        mock_operation = MagicMock(return_value="success")
        result = safe_git_operation(mock_operation)
        self.assertEqual(result, "success")
        mock_operation.assert_called_once()
        mock_print_error.assert_not_called()

    @patch("githydra.src.utils.git_helper.print_error")
    def test_safe_git_operation_failure(self, mock_print_error):
        mock_operation = MagicMock(side_effect=git.GitCommandError("cmd", 1, "error"))
        result = safe_git_operation(mock_operation)
        self.assertIsNone(result)
        mock_print_error.assert_called_once()

    def test_validate_branch_name_valid(self):
        self.assertTrue(validate_branch_name("feature/new-feature"))
        self.assertTrue(validate_branch_name("bugfix/issue-123"))

    def test_validate_branch_name_invalid(self):
        self.assertFalse(validate_branch_name("feature/new feature"))
        self.assertFalse(validate_branch_name("feature/new..feature"))
        self.assertFalse(validate_branch_name("/feature"))
        self.assertFalse(validate_branch_name("feature/"))
        self.assertFalse(validate_branch_name(".feature"))
        self.assertFalse(validate_branch_name("feature."))
        self.assertFalse(validate_branch_name(""))

    def test_validate_commit_message_valid(self):
        is_valid, msg = validate_commit_message("feat: Add new feature")
        self.assertTrue(is_valid)
        self.assertEqual(msg, "")

    def test_validate_commit_message_empty(self):
        is_valid, msg = validate_commit_message("")
        self.assertFalse(is_valid)
        self.assertEqual(msg, "Commit message cannot be empty")

    def test_validate_commit_message_too_short(self):
        is_valid, msg = validate_commit_message("ab")
        self.assertFalse(is_valid)
        self.assertEqual(msg, "Commit message is too short (minimum 3 characters)")

if __name__ == "__main__":
    unittest.main()
