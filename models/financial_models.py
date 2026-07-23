"""Domain models for financial facts and valuation inputs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


PeriodType = Literal["duration", "instant"]


@dataclass(frozen=True, slots=True)
class MetricDefinition:
    """Maps a normalized metric name to ordered SEC XBRL concepts."""

    name: str
    concepts: tuple[str, ...]
    period_type: PeriodType
    preferred_units: tuple[str, ...] = ("USD",)


@dataclass(frozen=True, slots=True)
class FactObservation:
    """A normalized observation from an SEC Company Facts response."""

    period_end: str
    value: float | int
    unit: str
    filed: str | None
    accession_number: str | None
    period_start: str | None = None

    def as_dict(self) -> dict[str, float | int | str | None]:
        """Return an MCP-serializable representation."""
        return {
            "period_start": self.period_start,
            "period_end": self.period_end,
            "value": self.value,
            "unit": self.unit,
            "filed": self.filed,
            "accession_number": self.accession_number,
        }
