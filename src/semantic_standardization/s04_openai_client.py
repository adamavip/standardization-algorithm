"""Minimal client for the OpenAI Responses API with structured JSON output."""

import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ENDPOINT = "https://api.openai.com/v1/responses"
DEFAULT_MODEL = "gpt-6-luna"
_PROJECT_ROOT = Path(__file__).resolve().parents[2]


class LLMError(RuntimeError):
    """The model call failed or returned an unusable response."""


def load_api_key(env_file: str | Path | None = None) -> str:
    """Return ``OPENAI_API_KEY`` from the environment or a ``.env`` file.

    Without ``env_file``, ``.env`` is looked up in the working directory and
    then in the project root.
    """
    key = os.environ.get("OPENAI_API_KEY", "")
    candidates = [Path(env_file)] if env_file else [Path(".env"), _PROJECT_ROOT / ".env"]
    for path in candidates:
        if key or not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            name, _, value = line.removeprefix("export ").partition("=")
            if name.strip() == "OPENAI_API_KEY":
                key = value.strip().strip("'\"")
    if not key:
        raise LLMError("OPENAI_API_KEY is not set (environment or .env)")
    return key


class _NoRedirect(HTTPRedirectHandler):
    """Never forward the API key to another host."""

    def redirect_request(self, *args, **kwargs):
        return None


class OpenAIClient:
    """Send one prompt and return the model's JSON text.

    Args:
        model: Model name.
        api_key: API key; read with :func:`load_api_key` when omitted.
        timeout: Seconds to wait for one response.
        max_output_tokens: Upper bound for reasoning plus answer tokens.
    """

    def __init__(self, model: str = DEFAULT_MODEL, api_key: str | None = None,
                 timeout: float = 300, max_output_tokens: int = 32_000):
        self.model = model
        self._api_key = api_key or load_api_key()
        self._timeout = timeout
        self._max_output_tokens = max_output_tokens
        self._open = build_opener(_NoRedirect()).open

    def complete(self, instructions: str, data: str, schema: dict) -> str:
        """Return the JSON text produced for ``data`` under ``schema``."""
        payload = {
            "model": self.model,
            "instructions": instructions,
            "input": data,
            "text": {"format": {"type": "json_schema", "name": "annotations",
                                "strict": True, "schema": schema}},
            "max_output_tokens": self._max_output_tokens,
            "store": False,
        }
        request = Request(
            ENDPOINT, data=json.dumps(payload, ensure_ascii=False).encode(), method="POST",
            headers={"Authorization": f"Bearer {self._api_key}",
                     "Content-Type": "application/json"},
        )
        try:
            with self._open(request, timeout=self._timeout) as response:
                result = json.loads(response.read())
        except HTTPError as error:
            raise LLMError(f"OpenAI HTTP {error.code}") from None
        except (URLError, OSError, ValueError) as error:
            raise LLMError(f"OpenAI request failed: {type(error).__name__}") from None

        if result.get("status") != "completed":
            reason = (result.get("incomplete_details") or {}).get("reason", result.get("status"))
            raise LLMError(f"OpenAI response not completed ({reason})")
        texts = [part["text"] for item in result.get("output", [])
                 if item.get("type") == "message"
                 for part in item.get("content", []) if part.get("type") == "output_text"]
        if len(texts) != 1:
            raise LLMError("Expected exactly one output text")
        return texts[0]
