"""Stateless Environment Execution Module for Phase S1."""

import os
import subprocess
import sys
from pathlib import Path
from typing import Any
from pydantic import BaseModel, Field

# Ensure package root is in sys.path for direct script execution
_pkg_root = str(Path(__file__).resolve().parent.parent)
if _pkg_root not in sys.path:
    sys.path.insert(0, _pkg_root)

from swe_agent.exceptions import Submitted


class EnvironmentConfig(BaseModel):
    """Configuration for execution environment."""
    cwd: str = Field(default_factory=os.getcwd)
    timeout: int = 30
    env: dict[str, str] = Field(default_factory=dict)


class LocalEnvironment:
    """Executes commands locally via independent, stateless subprocesses."""

    SUBMISSION_TOKEN = "COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"

    def __init__(self, config: EnvironmentConfig | None = None, **kwargs: Any):
        self.config = config or EnvironmentConfig(**kwargs)

    def execute(self, action: dict[str, Any], cwd: str = "", timeout: int | None = None) -> dict[str, Any]:
        """Execute a single shell command in a fresh stateless subprocess.

        Args:
            action: Dictionary containing 'command' key.
            cwd: Working directory (defaults to config.cwd).
            timeout: Command timeout in seconds.

        Returns:
            Dictionary with 'output', 'returncode', and 'exception_info'.
        """
        command = action.get("command", "").strip()
        if not command:
            return {"output": "", "returncode": 0, "exception_info": ""}

        exec_cwd = cwd or self.config.cwd or os.getcwd()
        exec_timeout = timeout or self.config.timeout
        exec_env = os.environ.copy()
        exec_env.update(self.config.env)

        try:
            result = subprocess.run(
                command,
                shell=True,
                text=True,
                cwd=exec_cwd,
                env=exec_env,
                capture_output=True,
                timeout=exec_timeout,
                encoding="utf-8",
                errors="replace",
            )
            # Combine stdout and stderr
            combined_output = result.stdout
            if result.stderr:
                combined_output = f"{combined_output}\n{result.stderr}".strip()

            output = {
                "output": combined_output,
                "returncode": result.returncode,
                "exception_info": "",
            }
        except subprocess.TimeoutExpired as e:
            output = {
                "output": getattr(e, "stdout", "") or "",
                "returncode": -1,
                "exception_info": f"Command timed out after {exec_timeout} seconds.",
            }
        except Exception as e:
            output = {
                "output": "",
                "returncode": -1,
                "exception_info": f"Execution error: {e}",
            }

        self._check_finished(output)
        return output

    def _check_finished(self, output: dict[str, Any]) -> None:
        """Inspect output for task submission signal and trigger Submitted exception."""
        lines = output.get("output", "").lstrip().splitlines(keepends=True)
        if lines and lines[0].strip() == self.SUBMISSION_TOKEN and output["returncode"] == 0:
            submission = "".join(lines[1:]).strip()
            raise Submitted(
                {
                    "role": "exit",
                    "content": submission,
                    "extra": {"exit_status": "Submitted", "submission": submission},
                }
            )
