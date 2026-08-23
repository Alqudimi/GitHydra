import git
import pytest


@pytest.fixture
def temp_repo(tmp_path):
    """Create a temporary git repository for testing."""
    repo_path = tmp_path / "test_repo"
    repo_path.mkdir()
    repo = git.Repo.init(repo_path)

    # Create a dummy file and commit it
    dummy_file = repo_path / "dummy.txt"
    dummy_file.write_text("initial content")
    repo.index.add([str(dummy_file)])
    repo.index.commit("Initial commit")

    return repo, repo_path


@pytest.fixture(autouse=True)
def mock_ai_service(mocker):
    """Mock AIService to avoid API calls during tests."""
    # We mock the instance in the module where it's used or defined
    try:
        mock = mocker.patch("githydra.src.ai_service.ai_service")
        mock.is_enabled.return_value = False
        return mock
    except ImportError:
        return None
