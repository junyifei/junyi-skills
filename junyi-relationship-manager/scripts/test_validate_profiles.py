#!/usr/bin/env python3
"""Regression test runner for junyi-relationship-manager v3 (Golden 6 Sections)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_profiles  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(validate_profiles.self_test())
