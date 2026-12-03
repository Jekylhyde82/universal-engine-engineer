"""Thin Responses API adapter. Tool execution remains host-governed."""
from dataclasses import dataclass
import os
from typing import Optional

from openai import OpenAI


@dataclass(frozen=True)
class OpenAIResult:
    text: str
    response_id: Optional[str]
    model: Optional[str]


class OpenAIResponsesAdapter:
    def __init__(self, client: OpenAI, model: str):
        if not isinstance(model, str) or not model.strip():
            raise ValueError("A non-empty model identifier is required.")
        self._client = client
        self._model = model.strip()

    @classmethod
    def from_environment(cls):
        key = os.environ.get("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("OPENAI_API_KEY is missing; use protected secret storage.")
        return cls(OpenAI(api_key=key), os.environ.get("OPENAI_MODEL", "gpt-5"))

    def generate(self, prompt: str, *, instructions: Optional[str] = None) -> OpenAIResult:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt must be a non-empty string")
        kwargs = {"model": self._model, "input": prompt}
        if instructions:
            kwargs["instructions"] = instructions
        response = self._client.responses.create(**kwargs)
        return OpenAIResult(
            text=getattr(response, "output_text", "") or "",
            response_id=getattr(response, "id", None),
            model=getattr(response, "model", self._model),
        )
