import pytest
from unittest.mock import MagicMock, patch
import git
import sys

# محاكاة click
from click.testing import CliRunner

def test_validate_branch_name_security():
    from githydra.src.utils.git_helper import validate_branch_name
    assert validate_branch_name("main") is True
    assert validate_branch_name("main; touch /tmp/pwned") is False

def test_merge_branch_blocked_injection():
    from githydra.src.commands.branch import merge_branch
    repo = MagicMock(spec=git.Repo)
    repo.git = MagicMock()
    repo.active_branch.name = "main"
    repo.branches = [MagicMock(name="main")]
    
    with patch('githydra.src.commands.branch.get_repo', return_value=repo),          patch('githydra.src.commands.branch.print_error') as mock_err:
        
        # استدعاء الدالة مباشرة بدون click
        merge_branch.callback("main; touch /tmp/pwned", no_ff=False)
        
        repo.git.merge.assert_not_called()
        assert mock_err.called
        args, _ = mock_err.call_args
        assert "Invalid branch name" in args[0]

def test_stash_apply_blocked_injection():
    from githydra.src.commands.stash import apply_stash
    repo = MagicMock(spec=git.Repo)
    repo.git = MagicMock()
    
    with patch('githydra.src.commands.stash.get_repo', return_value=repo),          patch('githydra.src.commands.stash.print_error') as mock_err:
        
        apply_stash.callback("0}; touch /tmp/pwned; #")
        
        repo.git.stash.assert_not_called()
        assert mock_err.called
        args, _ = mock_err.call_args
        assert "Invalid stash index" in args[0]

def test_reflog_show_blocked_injection():
    from githydra.src.commands.reflog import show_reflog
    repo = MagicMock(spec=git.Repo)
    repo.git = MagicMock()
    
    with patch('githydra.src.commands.reflog.get_repo', return_value=repo),          patch('githydra.src.commands.reflog.print_error') as mock_err:
        
        show_reflog.callback("HEAD; touch /tmp/pwned; #", 20, 'relative')
        
        repo.git.reflog.assert_not_called()
        assert mock_err.called
        args, _ = mock_err.call_args
        assert "Invalid reference" in args[0]

def test_rebase_start_blocked_injection():
    from githydra.src.commands.rebase import start_rebase
    repo = MagicMock(spec=git.Repo)
    repo.git = MagicMock()
    
    with patch('githydra.src.commands.rebase.get_repo', return_value=repo),          patch('githydra.src.commands.rebase.print_error') as mock_err:
        
        start_rebase.callback("main; touch /tmp/pwned; #", False, None, False, False)
        
        repo.git.rebase.assert_not_called()
        assert mock_err.called
        args, _ = mock_err.call_args
        assert "Invalid upstream reference" in args[0]
