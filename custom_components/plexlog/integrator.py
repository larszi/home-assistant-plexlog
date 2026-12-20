"""Pure power-to-energy integration (no Home Assistant imports)."""
from __future__ import annotations

MAX_GAP_SECONDS = 300


def split(value: float | None, part: str) -> float | None:
    """Return the requested part of a signed power value.

    part: "positive" -> max(value, 0); "negative" -> magnitude of the
    negative part; "all" -> value unchanged. None stays None.
    """
    if value is None:
        return None
    if part == "positive":
        return max(value, 0)
    if part == "negative":
        return max(-value, 0)
    return value


class EnergyIntegrator:
    """Trapezoidal integration of power (W) into energy (kWh)."""

    def __init__(self, total_kwh: float = 0.0, max_gap_s: float = MAX_GAP_SECONDS):
        self.total_kwh = total_kwh
        self._max_gap_s = max_gap_s
        self._last_power: float | None = None
        self._last_time: float | None = None

    def update(self, power_w: float | None, timestamp_s: float) -> float:
        """Add a sample and return the running total in kWh."""
        if power_w is None:
            self._last_power = None
            self._last_time = None
            return self.total_kwh
        if self._last_power is not None and self._last_time is not None:
            dt = timestamp_s - self._last_time
            if 0 < dt <= self._max_gap_s:
                avg_w = (self._last_power + power_w) / 2
                self.total_kwh += avg_w * dt / 3_600_000
        self._last_power = power_w
        self._last_time = timestamp_s
        return self.total_kwh
