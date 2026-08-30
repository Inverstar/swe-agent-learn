"""Unit tests for Minimal Core Agent in Phase S1."""

import json
import sys
from pathlib import Path
import pytest

# Ensure package root is in sys.path for direct script execution
_pkg_root = str(Path(__file__).resolve().parent.parent)
if _pkg_root not in sys.path:
    sys.path.insert(0, _pkg_root)

from swe_agent.agent import Agent, AgentConfig, parse_bash_action
from swe_agent.environment import LocalEnvironment
from swe_agent.exceptions import FormatError, LimitsExceeded
from swe_agent.model import MockModel


def test_action_parser():
    # Standard format
    content1 = "THOUGHT: check directory\n```bash\nls -la\n```"
    assert parse_bash_action(content1) == "ls -la"

    # mswea_bash_command format
    content2 = "```mswea_bash_command\npwd\n```"
    assert parse_bash_action(content2) == "pwd"

    # Multiple actions should raise FormatError
    content3 = "```bash\ncmd1\n```\n```bash\ncmd2\n```"
    with pytest.raises(FormatError):
        parse_bash_action(content3)

    # No backticks should raise FormatError
    content4 = "just plain text without code block"
    with pytest.raises(FormatError):
        parse_bash_action(content4)


def test_agent_initialization():
    model = MockModel()
    env = LocalEnvironment()
    agent = Agent(model=model, env=env)
    assert agent.step_count == 0
    assert len(agent.messages) == 0


def test_agent_single_step_loop():
    model = MockModel(
        responses=[
            "THOUGHT: checking files\n```bash\npython -c \"print('test step 1')\"\n```",
            "THOUGHT: submit\n```bash\npython -c \"print('COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\\nDone')\"\n```",
        ]
    )
    env = LocalEnvironment()
    agent = Agent(model=model, env=env)

    result = agent.run("Solve problem X")
    assert result["exit_status"] == "Submitted"
    assert "Done" in result["submission"]
    assert result["steps"] == 2
    assert len(agent.messages) >= 4  # System, User, Assistant, User Observation, Assistant, Exit


def test_agent_task_submission():
    model = MockModel(
        responses=[
            "THOUGHT: done\n```bash\npython -c \"print('COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\\nFinal Fix Patch')\"\n```",
        ]
    )
    env = LocalEnvironment()
    agent = Agent(model=model, env=env)

    result = agent.run("Quick task")
    assert result["exit_status"] == "Submitted"
    assert result["submission"] == "Final Fix Patch"


def test_agent_limits_exceeded():
    model = MockModel(
        responses=[
            "THOUGHT: step 1\n```bash\npython -c \"print('step 1')\"\n```",
            "THOUGHT: step 2\n```bash\npython -c \"print('step 2')\"\n```",
            "THOUGHT: step 3\n```bash\npython -c \"print('step 3')\"\n```",
        ]
    )
    env = LocalEnvironment()
    config = AgentConfig(step_limit=2)
    agent = Agent(model=model, env=env, config=config)

    result = agent.run("Long task")
    assert result["exit_status"] == "LimitsExceeded"
    assert result["steps"] == 2


def test_agent_save_trajectory(tmp_path: Path):
    out_file = tmp_path / "test_traj.json"
    model = MockModel(
        responses=[
            "THOUGHT: done\n```bash\npython -c \"print('COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\\nPatch Saved')\"\n```",
        ]
    )
    env = LocalEnvironment()
    config = AgentConfig(output_path=out_file)
    agent = Agent(model=model, env=env, config=config)

    result = agent.run("Save test")
    assert out_file.is_file()
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert "messages" in data
    assert data["info"]["steps"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
