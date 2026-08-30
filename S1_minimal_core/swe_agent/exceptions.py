"""Exceptions for SWE Agent Flow Control."""

from typing import Any


class AgentException(Exception):
    """Base exception for agent execution."""
    pass


class InterruptAgentFlow(AgentException):
    """Base exception indicating an interruption in the agent loop."""

    def __init__(self, message: dict[str, Any]):
        self.message = message
        super().__init__(message.get("content", ""))


class Submitted(InterruptAgentFlow):
    """Raised when the agent outputs the completion signal."""
    pass


class FormatError(InterruptAgentFlow):
    """Raised when the agent's output cannot be parsed into an action."""
    pass


class LimitsExceeded(InterruptAgentFlow):
    """Raised when step limit or cost limit is reached."""
    pass
