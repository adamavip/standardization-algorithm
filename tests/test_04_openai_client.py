import io
import json

import pytest

from semantic_standardization.s04_openai_client import LLMError, OpenAIClient, load_api_key


def test_load_api_key_from_env_file(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    env = tmp_path / ".env"
    env.write_text("OTHER=1\nexport OPENAI_API_KEY='sk-test'\n")
    assert load_api_key(env) == "sk-test"
    monkeypatch.setenv("OPENAI_API_KEY", "sk-env")
    assert load_api_key(env) == "sk-env"
    monkeypatch.delenv("OPENAI_API_KEY")
    with pytest.raises(LLMError):
        load_api_key(tmp_path / "missing.env")


def _client_returning(response: dict, sent: list) -> OpenAIClient:
    client = OpenAIClient(api_key="sk-test")

    def fake_open(request, timeout):
        sent.append(json.loads(request.data))
        return io.BytesIO(json.dumps(response).encode())

    client._open = fake_open
    return client


def test_complete_sends_strict_schema_and_returns_text():
    sent = []
    response = {"status": "completed", "output": [
        {"type": "reasoning"},
        {"type": "message", "content": [{"type": "output_text", "text": '{"items": []}'}]},
    ]}
    client = _client_returning(response, sent)
    assert client.complete("rules", "[]", {"type": "object"}) == '{"items": []}'
    assert sent[0]["text"]["format"]["strict"] is True and sent[0]["store"] is False


def test_incomplete_response_raises():
    client = _client_returning(
        {"status": "incomplete", "incomplete_details": {"reason": "max_output_tokens"}}, [])
    with pytest.raises(LLMError, match="max_output_tokens"):
        client.complete("rules", "[]", {})
