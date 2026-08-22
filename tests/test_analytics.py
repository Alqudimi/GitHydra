import pytest
from unittest.mock import MagicMock, patch
from githydra.src.analytics.weekly_reports import WeeklyReport
from datetime import datetime

class TestWeeklyReport:
    @patch('git.Repo')
    def test_generate_report_basic(self, mock_repo):
        """Test basic report generation without AI."""
        mock_repo_instance = mock_repo.return_value
        
        # Mock commits
        mock_commit = MagicMock()
        mock_commit.hexsha = "abcdef123"
        mock_commit.author = "Test Author"
        mock_commit.committed_date = datetime.now().timestamp()
        mock_commit.message = "Test commit message"
        mock_commit.stats.files = {"file1.py": {}}
        mock_commit.stats.total = {"insertions": 10, "deletions": 5}
        
        mock_repo_instance.iter_commits.return_value = [mock_commit]
        # Mocking repo.commit to return the same mock_commit when sha is passed
        mock_repo_instance.commit.return_value = mock_commit
        
        with patch('githydra.src.ai_service.ai_service.is_enabled', return_value=False):
            report_gen = WeeklyReport(".")
            report = report_gen.generate_report(weeks=1)
            
            assert report["total_commits"] == 1
            assert "Test Author" in report["contributors"]
            assert report["lines_stats"]["added"] == 10
            assert report["ai_summary"] is None

    @patch('git.Repo')
    def test_generate_report_with_ai(self, mock_repo):
        """Test report generation with AI summary."""
        mock_repo_instance = mock_repo.return_value
        mock_commit = MagicMock()
        mock_commit.committed_date = datetime.now().timestamp()
        mock_repo_instance.iter_commits.return_value = [mock_commit]
        mock_repo_instance.commit.return_value = mock_commit
        
        with patch('githydra.src.ai_service.ai_service.is_enabled', return_value=True), \
             patch('githydra.src.ai_service.ai_service.summarize_changes', return_value="AI Generated Summary"):
            
            report_gen = WeeklyReport(".")
            report = report_gen.generate_report(weeks=1)
            
            assert report["ai_summary"] == "AI Generated Summary"
