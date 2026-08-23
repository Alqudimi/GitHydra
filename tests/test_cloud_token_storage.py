from pathlib import Path

from githydra.src.commands import cloud


def test_save_github_token_uses_private_permissions(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", staticmethod(lambda: tmp_path))

    token_path = cloud.save_github_token("ghp-test-token")

    assert token_path == tmp_path / ".githydra" / "github_token"
    assert token_path.read_text() == "ghp-test-token"
    assert (token_path.stat().st_mode & 0o777) == 0o600
    assert (token_path.parent.stat().st_mode & 0o777) == 0o700


def test_save_github_token_repairs_permissions_on_existing_paths(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", staticmethod(lambda: tmp_path))
    config_dir = tmp_path / ".githydra"
    config_dir.mkdir(mode=0o755)
    token_path = config_dir / "github_token"
    token_path.write_text("old-token")
    config_dir.chmod(0o755)
    token_path.chmod(0o644)

    cloud.save_github_token("new-token")

    assert token_path.read_text() == "new-token"
    assert (token_path.stat().st_mode & 0o777) == 0o600
    assert (config_dir.stat().st_mode & 0o777) == 0o700
