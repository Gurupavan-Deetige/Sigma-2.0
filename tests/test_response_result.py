"""Tests for Sigma response results."""

from __future__ import annotations

import pytest

from response import ResponseResult


def test_response_result_to_dict_contains_required_fields() -> None:
    result = ResponseResult(
        request_text="What is my name?",
        intent="RETRIEVE_MEMORY",
        response_text="Your name is Gurupavan.",
        data={"entity": "Gurupavan"},
    )

    assert result.to_dict() == {
        "request_text": "What is my name?",
        "intent": "RETRIEVE_MEMORY",
        "response_text": "Your name is Gurupavan.",
        "success": True,
        "confidence": 1.0,
        "data": {"entity": "Gurupavan"},
    }


def test_response_result_rejects_empty_response_text() -> None:
    with pytest.raises(ValueError, match="Response text"):
        ResponseResult(
            request_text="Hello",
            intent="UNKNOWN",
            response_text="",
        )


def test_response_result_rejects_invalid_confidence() -> None:
    with pytest.raises(ValueError, match="confidence"):
        ResponseResult(
            request_text="Hello",
            intent="UNKNOWN",
            response_text="I do not understand that yet.",
            confidence=1.5,
        )
