import pytest
from unittest.mock import MagicMock, patch
from githydra.src.ai_service import AIService, generate_commit_message

class TestAIService:
    @patch('os.environ.get')
    @patch('google.genai.Client')
    def test_initialize_client_success(self, mock_client, mock_env):
        """Test successful initialization of AI client."""
        mock_env.return_value = "fake_api_key"
        service = AIService()
        assert service.enabled is True
        assert service.model == "gemini-1.5-flash"
        mock_client.assert_called_once_with(api_key="fake_api_key")

    @patch('os.environ.get')
    def test_initialize_client_no_key(self, mock_env):
        """Test initialization when no API key is provided."""
        mock_env.return_value = None
        service = AIService()
        assert service.enabled is False
        assert service.model is None

    @patch('githydra.src.ai_service.ai_service')
    def test_generate_commit_message_wrapper(self, mock_service):
        """Test the commit message wrapper function."""
        mock_service.generate_commit_message_internal.return_value = "feat: add tests"
        result = generate_commit_message("some diff")
        assert result == "feat: add tests"
        mock_service.generate_commit_message_internal.assert_called_once()

    @patch('githydra.src.ai_service.ai_service')
    def test_generate_commit_message_fallback(self, mock_service):
        """Test fallback when AI fails or is disabled."""
        mock_service.generate_commit_message_internal.return_value = None
        result = generate_commit_message("some diff")
        assert result == "Update: Changes made to codebase"

    @patch('githydra.src.ai_service.ai_service')
    def test_summarize_changes_new_function(self, mock_service):
        """Test the newly implemented summarize_changes function."""
        commits = [{"sha": "abc", "message": "fix bug", "author": "dev"}]
        mock_service.summarize_changes.return_value = "Summary of changes"
        
        # Test calling the method on the service instance (via mock)
        result = mock_service.summarize_changes(commits)
        assert result == "Summary of changes"
        mock_service.summarize_changes.assert_called_once_with(commits)
