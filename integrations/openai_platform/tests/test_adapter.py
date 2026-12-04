import pytest
from universal_engine_openai.adapter import OpenAIResponsesAdapter


def test_blank_model_rejected():
    with pytest.raises(ValueError):
        OpenAIResponsesAdapter(object(), " ")


def test_blank_prompt_rejected():
    adapter = OpenAIResponsesAdapter(object(), "model-id")
    with pytest.raises(ValueError):
        adapter.generate(" ")
