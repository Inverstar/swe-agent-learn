"""Pytest fixtures and environment configuration for Phase S1."""

import sys
from pathlib import Path

# Ensure S1_minimal_core root is in sys.path
_pkg_root = str(Path(__file__).resolve().parent.parent)
if _pkg_root not in sys.path:
    sys.path.insert(0, _pkg_root)
