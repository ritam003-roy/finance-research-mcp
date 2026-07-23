"""Reusable extraction and normalization for SEC Company Facts responses."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import date
from typing import Any

from models.financial_models import FactObservation, MetricDefinition
from utils.constants import ANNUAL_MAXIMUM_DAYS, ANNUAL_MINIMUM_DAYS, FINANCIAL_METRICS


def extract_metric_history(
    company_facts: Mapping[str, Any],
    definition: MetricDefinition,
    years: int = 5,
) -> list[FactObservation]:
    """Return latest-filed annual or instant observations for a normalized metric."""
    if years <= 0:
        raise ValueError("Years must be greater than zero.")

    concept = _find_concept(company_facts, definition)
    if concept is None:
        return []
    unit, records = _select_unit_records(concept, definition.preferred_units)
    if unit is None:
        return []

    observations: dict[str, FactObservation] = {}
    for record in records:
        observation = _to_observation(record, definition.period_type, unit)
        if observation is None:
            continue
        existing = observations.get(observation.period_end)
        if existing is None or (observation.filed or "") > (existing.filed or ""):
            observations[observation.period_end] = observation

    return sorted(observations.values(), key=lambda item: item.period_end, reverse=True)[:years]


def extract_financial_histories(
    company_facts: Mapping[str, Any], years: int = 5
) -> dict[str, list[FactObservation]]:
    """Extract all supported financial metrics from one Company Facts response."""
    return {
        definition.name: extract_metric_history(company_facts, definition, years)
        for definition in FINANCIAL_METRICS
    }


def extract_us_gaap_concept_history(
    company_facts: Mapping[str, Any], concept_name: str, unit: str, years: int
) -> tuple[Mapping[str, Any], list[FactObservation]]:
    """Extract an annual history for an explicitly requested US-GAAP concept."""
    if years <= 0:
        raise ValueError("Years must be greater than zero.")
    facts = company_facts.get("facts", {})
    us_gaap = facts.get("us-gaap", {}) if isinstance(facts, Mapping) else {}
    if not isinstance(us_gaap, Mapping) or concept_name not in us_gaap:
        raise ValueError(f"US-GAAP concept '{concept_name}' was not found.")
    concept = us_gaap[concept_name]
    if not isinstance(concept, Mapping):
        raise ValueError(f"US-GAAP concept '{concept_name}' was not found.")
    units = concept.get("units", {})
    if not isinstance(units, Mapping) or unit not in units:
        available_units = list(units.keys()) if isinstance(units, Mapping) else []
        raise ValueError(f"Unit '{unit}' not available. Available units: {available_units}")
    records = units[unit]
    if not isinstance(records, list):
        return concept, []

    observations: dict[str, FactObservation] = {}
    for record in records:
        if not isinstance(record, Mapping):
            continue
        observation = _to_observation(record, "duration", unit)
        if observation is None:
            continue
        existing = observations.get(observation.period_end)
        if existing is None or (observation.filed or "") > (existing.filed or ""):
            observations[observation.period_end] = observation
    history = sorted(observations.values(), key=lambda item: item.period_end, reverse=True)
    return concept, history[:years]


def latest_values(
    histories: Mapping[str, list[FactObservation]],
) -> dict[str, float | int | None]:
    """Return most recent values and derived measures from metric histories."""
    values: dict[str, float | int | None] = {
        name: history[0].value if history else None for name, history in histories.items()
    }
    capex = _number(values.get("capex"))
    operating_cash_flow = _number(values.get("operating_cash_flow"))
    debt = _sum_values(values.get("debt_current"), values.get("debt_noncurrent"))
    values["capex"] = abs(capex) if capex is not None else None
    values["debt"] = debt
    values["free_cash_flow"] = (
        operating_cash_flow - abs(capex)
        if operating_cash_flow is not None and capex is not None
        else None
    )
    operating_income = _number(values.get("operating_income"))
    depreciation = _number(values.get("depreciation_amortization"))
    values["ebitda"] = (
        operating_income + depreciation
        if operating_income is not None and depreciation is not None
        else None
    )
    values["book_value"] = values.get("shareholders_equity")
    values["market_cap"] = None
    values["enterprise_value"] = None
    return values


def history_as_dicts(histories: Mapping[str, Iterable[FactObservation]]) -> dict[str, list[dict[str, Any]]]:
    """Convert fact observations to JSON-compatible MCP output."""
    return {name: [observation.as_dict() for observation in history] for name, history in histories.items()}


def _find_concept(
    company_facts: Mapping[str, Any], definition: MetricDefinition
) -> Mapping[str, Any] | None:
    facts = company_facts.get("facts", {})
    if not isinstance(facts, Mapping):
        return None
    us_gaap = facts.get("us-gaap", {})
    if not isinstance(us_gaap, Mapping):
        return None
    for concept_name in definition.concepts:
        concept = us_gaap.get(concept_name)
        if isinstance(concept, Mapping):
            return concept
    return None


def _select_unit_records(
    concept: Mapping[str, Any], preferred_units: tuple[str, ...]
) -> tuple[str | None, list[Mapping[str, Any]]]:
    units = concept.get("units", {})
    if not isinstance(units, Mapping):
        return None, []
    for unit in preferred_units:
        records = units.get(unit)
        if isinstance(records, list):
            return unit, [record for record in records if isinstance(record, Mapping)]
    for unit, records in units.items():
        if isinstance(unit, str) and isinstance(records, list):
            return unit, [record for record in records if isinstance(record, Mapping)]
    return None, []


def _to_observation(
    record: Mapping[str, Any], period_type: str, unit: str
) -> FactObservation | None:
    if record.get("form") != "10-K":
        return None
    end_date = record.get("end")
    value = record.get("val")
    if not isinstance(end_date, str) or not isinstance(value, (int, float)):
        return None

    start_date = record.get("start")
    if period_type == "duration":
        if not isinstance(start_date, str) or not _is_annual_duration(start_date, end_date):
            return None
    return FactObservation(
        period_start=start_date if isinstance(start_date, str) else None,
        period_end=end_date,
        value=value,
        unit=unit,
        filed=record.get("filed") if isinstance(record.get("filed"), str) else None,
        accession_number=record.get("accn") if isinstance(record.get("accn"), str) else None,
    )


def _is_annual_duration(start_date: str, end_date: str) -> bool:
    try:
        duration_days = (date.fromisoformat(end_date) - date.fromisoformat(start_date)).days
    except ValueError:
        return False
    return ANNUAL_MINIMUM_DAYS <= duration_days <= ANNUAL_MAXIMUM_DAYS


def _number(value: float | int | None) -> float | int | None:
    return value if isinstance(value, (float, int)) else None


def _sum_values(*values: float | int | None) -> float | int | None:
    known_values = [value for value in values if isinstance(value, (float, int))]
    return sum(known_values) if known_values else None
