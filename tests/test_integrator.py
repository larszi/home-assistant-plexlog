"""Tests for the pure energy integrator (no Home Assistant needed)."""
import importlib.util
from pathlib import Path

import pytest

_path = Path(__file__).parent.parent / "custom_components" / "plexlog" / "integrator.py"
_spec = importlib.util.spec_from_file_location("integrator", _path)
integrator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(integrator)

EnergyIntegrator = integrator.EnergyIntegrator
split = integrator.split


def test_split_positive_part():
    assert split(100, "positive") == 100
    assert split(-100, "positive") == 0


def test_split_negative_part_returns_magnitude():
    assert split(-100, "negative") == 100
    assert split(100, "negative") == 0


def test_split_all_and_none():
    assert split(5, "all") == 5
    assert split(None, "positive") is None


def test_first_sample_adds_nothing():
    i = EnergyIntegrator(total_kwh=1.0)
    assert i.update(1000, 0) == 1.0


def test_constant_power_one_hour():
    i = EnergyIntegrator(max_gap_s=7200)
    i.update(1000, 0)
    assert i.update(1000, 3600) == pytest.approx(1.0)


def test_trapezoid():
    i = EnergyIntegrator(max_gap_s=7200)
    i.update(0, 0)
    assert i.update(2000, 3600) == pytest.approx(1.0)


def test_none_sample_is_skipped_and_resets_baseline():
    i = EnergyIntegrator()
    i.update(1000, 0)
    assert i.update(None, 20) == 0
    # next sample has no baseline, so adds nothing
    assert i.update(1000, 40) == 0


def test_gap_longer_than_max_is_ignored():
    i = EnergyIntegrator(max_gap_s=300)
    i.update(1000, 0)
    assert i.update(1000, 3600) == 0


def test_never_decreases_on_time_going_backwards():
    i = EnergyIntegrator()
    i.update(1000, 100)
    assert i.update(1000, 50) == 0


def test_realistic_20s_polling():
    i = EnergyIntegrator()
    for n in range(181):  # 1 hour at 20 s
        i.update(1000, n * 20)
    assert i.total_kwh == pytest.approx(1.0)


def test_implausible_sample_is_ignored():
    i = EnergyIntegrator(max_power_w=30000)
    i.update(1000, 0)
    assert i.update(-61042, 20) == pytest.approx(1000 * 0 / 3_600_000)
    # baseline reset: next valid sample adds nothing
    assert i.update(1000, 40) == 0
    assert i.update(1000, 60) > 0


def test_limit_boundary_is_accepted():
    i = EnergyIntegrator(max_power_w=30000)
    i.update(30000, 0)
    assert i.update(30000, 20) > 0
