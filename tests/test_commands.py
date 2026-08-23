import os

from click.testing import CliRunner

from githydra.src.commands.init import init_cmd
from githydra.src.commands.status import status_cmd


def test_init_command(tmp_path):
    runner = CliRunner()
    repo_path = tmp_path / "new_repo"

    result = runner.invoke(init_cmd, [str(repo_path)])
    assert result.exit_code == 0
    assert os.path.exists(repo_path / ".git")


def test_status_command(temp_repo, mocker):
    _, repo_path = temp_repo
    runner = CliRunner()

    # Mock console to avoid Rich output issues in tests
    mocker.patch("githydra.src.commands.status.console")

    # Change directory to repo_path
    os.chdir(repo_path)

    result = runner.invoke(status_cmd)
    assert result.exit_code == 0
