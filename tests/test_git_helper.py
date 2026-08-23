from githydra.src.utils.git_helper import (
    get_branch_list,
    get_remote_list,
    get_repo,
    is_git_repo,
    validate_branch_name,
    validate_commit_message,
)


def test_is_git_repo(temp_repo):
    _, repo_path = temp_repo
    assert is_git_repo(str(repo_path)) is True
    assert is_git_repo("/tmp/non_existent_path_12345") is False


def test_get_repo(temp_repo):
    _, repo_path = temp_repo
    retrieved_repo = get_repo(str(repo_path))
    assert retrieved_repo is not None
    assert retrieved_repo.working_dir == str(repo_path)


def test_validate_branch_name():
    assert validate_branch_name("feature/new-ui") is True
    assert validate_branch_name("main") is True
    assert validate_branch_name("invalid name") is False
    assert validate_branch_name("invalid..name") is False
    assert validate_branch_name("invalid:name") is False


def test_validate_commit_message():
    is_valid, error = validate_commit_message("feat: add new feature")
    assert is_valid is True

    is_valid, error = validate_commit_message("")
    assert is_valid is False
    assert "empty" in error.lower()

    is_valid, error = validate_commit_message("a")
    assert is_valid is False
    assert "short" in error.lower()


def test_get_branch_list(temp_repo):
    repo, _ = temp_repo
    # Default branch is usually master or main
    branches = get_branch_list(repo)
    assert len(branches) >= 1
    assert any(is_current for _, is_current in branches)


def test_get_remote_list(temp_repo):
    repo, _ = temp_repo
    # No remotes by default
    remotes = get_remote_list(repo)
    assert len(remotes) == 0

    # Add a remote
    repo.create_remote("origin", "https://github.com/user/repo.git")
    remotes = get_remote_list(repo)
    assert len(remotes) == 1
    assert remotes[0][0] == "origin"
