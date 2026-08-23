import json

from githydra.src.ai_service import AIService


class MockResponse:
    def __init__(self, text):
        self.text = text


def test_ai_service_disabled_by_default():
    service = AIService()
    assert service.is_enabled() is False
    assert service.generate_commit_message_internal("diff") is None


def test_generate_commit_message_success(mocker):
    service = AIService()
    service.enabled = True
    service.model = "gemini-1.5-flash"

    mock_client = mocker.Mock()
    mock_client.models.generate_content.return_value = MockResponse("feat: test commit")
    service.client = mock_client

    msg = service.generate_commit_message_internal("some diff")
    assert msg == "feat: test commit"


def test_review_code_json_parsing(mocker):
    service = AIService()
    service.enabled = True
    service.model = "gemini-1.5-flash"

    mock_client = mocker.Mock()
    json_response = {
        "quality_score": 8,
        "issues": ["issue 1"],
        "suggestions": ["sug 1"],
        "security_concerns": [],
    }
    mock_client.models.generate_content.return_value = MockResponse(json.dumps(json_response))
    service.client = mock_client

    review = service.review_code_internal("print('hello')")
    assert review["quality_score"] == 8
    assert review["issues"] == ["issue 1"]


def test_detect_bugs_list_parsing(mocker):
    service = AIService()
    service.enabled = True
    service.model = "gemini-1.5-flash"

    mock_client = mocker.Mock()
    bugs_list = ["bug 1", "bug 2"]
    mock_client.models.generate_content.return_value = MockResponse(json.dumps(bugs_list))
    service.client = mock_client

    bugs = service.detect_bugs_internal("print('hello')")
    assert len(bugs) == 2
    assert bugs[0] == "bug 1"
