"""Model Abstraction and Providers for Phase S1."""

import os
import sys
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

# Ensure package root is in sys.path for direct script execution
_pkg_root = str(Path(__file__).resolve().parent.parent)
if _pkg_root not in sys.path:
    sys.path.insert(0, _pkg_root)


class BaseModel(ABC):
    """Abstract base class for model providers."""

    @abstractmethod
    def query(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        """Query the model with message history and return model response message."""
        pass


class MockModel(BaseModel):
    """Mock model returning a predefined sequence of responses for deterministic testing."""

    def __init__(self, responses: list[str] | None = None):
        self.responses = responses or []
        self.call_count = 0

    def query(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        if self.call_count < len(self.responses):
            content = self.responses[self.call_count]
        else:
            # Default fallback submission response
            content = "THOUGHT: Task complete.\n```bash\necho COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\nMock Patch Fixed\n```"
        self.call_count += 1
        return {
            "role": "assistant",
            "content": content,
            "extra": {"cost": 0.0, "call_index": self.call_count},
        }


class LiteLLMModel(BaseModel):
    """Real LLM model wrapper using litellm if installed."""

    def __init__(self, model_name: str | None = None, **kwargs: Any):
        self.model_name = model_name or os.getenv("SWE_MODEL_NAME", "gpt-4o-mini")
        self.kwargs = kwargs

    def query(self, messages: list[dict[str, Any]]) -> dict[str, Any]:
        try:
            import litellm
        except ImportError:
            raise RuntimeError("litellm is not installed. Please install with `pip install litellm` or use MockModel.")

        # Clean messages by removing internal extra keys
        cleaned_messages = [
            {"role": m.get("role", "user"), "content": m.get("content", "")}
            for m in messages
            if m.get("role") != "exit"
        ]

        response = litellm.completion(
            model=self.model_name,
            messages=cleaned_messages,
            **self.kwargs,
        )
        content = response.choices[0].message.content or ""
        cost = 0.0
        try:
            cost = litellm.cost_calculator.completion_cost(response, model=self.model_name)
        except Exception:
            pass

        return {
            "role": "assistant",
            "content": content,
            "extra": {"cost": cost, "response": response.model_dump()},
        }
