"""Packaging consistency tests: metadata, entry point, package data."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _pyproject():
    try:
        import tomllib
    except ImportError:  # Python < 3.11 (tomli comes with the dev extra)
        import tomli as tomllib
    with open(ROOT / "pyproject.toml", "rb") as fh:
        return tomllib.load(fh)


def test_pyproject_version_matches_package():
    from githydra import __version__
    data = _pyproject()
    # version is dynamic; assert it is declared as such and the attr resolves
    assert "version" in data["project"]["dynamic"]
    assert __version__ == "3.2.1"


def test_author_metadata_is_current():
    data = _pyproject()
    author = data["project"]["authors"][0]
    assert author["name"] == "Abdulaziz Mohammed Alqudimi"
    assert author["email"] == "abodx1234freey@gmail.com"


def test_console_script_registered():
    data = _pyproject()
    assert data["project"]["scripts"]["githydra"] == "githydra.__main__:cli"


def test_optional_extras_declared():
    data = _pyproject()
    extras = data["project"]["optional-dependencies"]
    assert "flask" in " ".join(extras["web"]).lower()
    assert any("google-genai" in dep for dep in extras["ai"])
    assert any("pytest" in dep for dep in extras["dev"])


def test_templates_json_is_valid_and_shipped():
    import githydra
    path = Path(githydra.__file__).parent / "templates.json"
    assert path.exists(), "templates.json must ship inside the package"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    assert len(data) > 0


def test_web_dashboard_ships_with_package():
    import githydra
    package = Path(githydra.__file__).parent / "web"
    assert (package / "app.py").exists()
    templates = package / "templates"
    html_files = list(templates.glob("*.html"))
    assert len(html_files) >= 10, "web dashboard templates must ship in the wheel"
    assert (package / "static" / "css" / "styles.css").exists()
    assert (package / "static" / "js" / "main.js").exists()


def test_entry_point_importable_from_installed_package():
    """The whole CLI must import without optional extras installed.

    Regression test for the 3.1.0 bug where `from google import genai`
    at module level broke `githydra --version` on a plain install.
    """
    from githydra.__main__ import cli  # noqa: F401
    from githydra.src import ai_service
    assert hasattr(ai_service, "ai_service")
    # disabled (no API key / SDK) must not raise
    assert ai_service.is_ai_enabled() in (True, False)


def test_ai_service_disabled_without_sdk(monkeypatch):
    """Without an API key the service degrades to disabled, never raises."""
    from githydra.src.ai_service import AIService
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    service = AIService()
    assert service.is_enabled() is False
    assert service.generate_commit_message_internal("diff --git") is None


def test_ai_service_model_is_not_a_tuple(monkeypatch):
    """Regression: `self.model = "gemini-1.5-flash",` stored a tuple."""
    from githydra.src.ai_service import AIService
    monkeypatch.setenv("GEMINI_API_KEY", "dummy-key-for-test")
    service = AIService()
    if service.is_enabled():  # real SDK present
        assert isinstance(service.model, str) and "," not in service.model
    else:
        assert service.model is None
