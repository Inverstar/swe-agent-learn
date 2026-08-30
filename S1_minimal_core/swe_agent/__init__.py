"""SWE Agent Minimal Core Package (Phase S1)."""

import sys
from pathlib import Path

# Ensure package root is in sys.path
_pkg_root = str(Path(__file__).resolve().parent.parent)
if _pkg_root not in sys.path:
    sys.path.insert(0, _pkg_root)

from swe_agent.agent import Agent, AgentConfig, parse_bash_action
from swe_agent.environment import EnvironmentConfig, LocalEnvironment
from swe_agent.exceptions import (
    AgentException,
    FormatError,
    InterruptAgentFlow,
    LimitsExceeded,
    Submitted,
)
from swe_agent.model import BaseModel, LiteLLMModel, MockModel

__all__ = [
    "Agent",
    "AgentConfig",
    "parse_bash_action",
    "LocalEnvironment",
    "EnvironmentConfig",
    "BaseModel",
    "MockModel",
    "LiteLLMModel",
    "AgentException",
    "InterruptAgentFlow",
    "Submitted",
    "FormatError",
    "LimitsExceeded",
]
