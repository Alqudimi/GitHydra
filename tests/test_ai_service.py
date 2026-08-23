import os
import subprocess
import sys
import types
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from githydra.src.ai_service import AIService


def test_ai_service_is_optional_without_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    service = AIService()

    assert service.is_enabled() is False


def test_ai_service_uses_compatible_client_and_string_model(monkeypatch):
    fake_client = Mock()
    fake_genai = types.SimpleNamespace(Client=Mock(return_value=fake_client))
    fake_google = types.ModuleType("google")
    fake_google.genai = fake_genai
    monkeypatch.setitem(sys.modules, "google", fake_google)
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    service = AIService()

    assert service.is_enabled() is True
    assert service.model == "gemini-1.5-flash"
    fake_genai.Client.assert_called_once_with(api_key="test-key")


def test_cli_help_starts_without_gemini_api_key():
    environment = os.environ.copy()
    environment.pop("GEMINI_API_KEY", None)

    result = subprocess.run(
        [sys.executable, "-m", "githydra", "--help"],
        capture_output=True,
        text=True,
        env=environment,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "GitHydra" in result.stdout
