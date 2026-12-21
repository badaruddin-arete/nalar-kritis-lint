"""Konfigurasi bersama pengujian."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from hypothesis import HealthCheck, settings

settings.register_profile(
    "ci", max_examples=300, deadline=None, suppress_health_check=[HealthCheck.too_slow]
)
settings.register_profile("dev", max_examples=60, deadline=None)
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "dev"))

AKAR = Path(__file__).resolve().parent.parent


@pytest.fixture
def akar() -> Path:
    return AKAR


@pytest.fixture
def folder_contoh() -> Path:
    return AKAR / "data" / "contoh"
