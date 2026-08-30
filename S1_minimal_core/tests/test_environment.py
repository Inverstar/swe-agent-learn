"""Unit tests for LocalEnvironment in Phase S1."""

import os
import sys
from pathlib import Path
import pytest

# Ensure package root is in sys.path for direct script execution
_pkg_root = str(Path(__file__).resolve().parent.parent)
if _pkg_root not in sys.path:
    sys.path.insert(0, _pkg_root)

from swe_agent.environment import EnvironmentConfig, LocalEnvironment
from swe_agent.exceptions import Submitted


def test_local_command_execution():
    env = LocalEnvironment()
    # Run python inline command for cross-platform compatibility
    res = env.execute({"command": "python -c \"print('Hello S1')\""})
    assert res["returncode"] == 0
    assert "Hello S1" in res["output"]
    assert res["exception_info"] == ""


def test_empty_command():
    env = LocalEnvironment()
    res = env.execute({"command": ""})
    assert res["returncode"] == 0
    assert res["output"] == ""


def test_submission_trigger():
    env = LocalEnvironment()
    cmd = "python -c \"print('COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\\nFixed Issue Patch')\""
    with pytest.raises(Submitted) as exc_info:
        env.execute({"command": cmd})
    
    assert exc_info.value.message["extra"]["exit_status"] == "Submitted"
    assert "Fixed Issue Patch" in exc_info.value.message["extra"]["submission"]


def test_environment_timeout():
    env = LocalEnvironment(timeout=1)
    # Run a sleep command that exceeds 1s timeout
    cmd = "python -c \"import time; time.sleep(3)\""
    res = env.execute({"command": cmd})
    assert res["returncode"] == -1
    assert "timed out" in res["exception_info"].lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
