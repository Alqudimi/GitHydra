import pytest
from unittest.mock import MagicMock, patch
from githydra.src.utils.git_helper import get_repo, is_git_repo, get_branch_list, get_remote_list

class TestGitHelper:
    @patch('git.Repo')
    def test_get_repo_success(self, mock_repo):
        """Test successful retrieval of repository."""
        repo = get_repo(".")
        assert repo is not None
        mock_repo.assert_called_once()

    @patch('git.Repo')
    def test_is_git_repo(self, mock_repo):
        """Test checking if path is a git repo."""
        assert is_git_repo(".") is True
        
        import git
        mock_repo.side_effect = git.InvalidGitRepositoryError
        assert is_git_repo("/invalid") is False

    @patch('git.Repo')
    def test_get_branch_list(self, mock_repo):
        """Test getting branch list."""
        mock_repo_instance = mock_repo.return_value
        mock_branch = MagicMock()
        mock_branch.name = "main"
        mock_repo_instance.branches = [mock_branch]
        mock_repo_instance.active_branch.name = "main"
        
        branches = get_branch_list(mock_repo_instance)
        assert len(branches) == 1
        assert branches[0] == ("main", True)

    @patch('git.Repo')
    def test_get_remote_list(self, mock_repo):
        """Test getting remote list."""
        mock_repo_instance = mock_repo.return_value
        mock_remote = MagicMock()
        mock_remote.name = "origin"
        mock_remote.urls = ["https://github.com/user/repo.git"]
        mock_repo_instance.remotes = [mock_remote]
        
        remotes = get_remote_list(mock_repo_instance)
        assert len(remotes) == 1
        assert remotes[0] == ("origin", "https://github.com/user/repo.git")
