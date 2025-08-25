"""
Confidence engine integrating calendar factors.

Inputs (factors dict):
{
  'sources_total': int,
  'sources_firm': int,
  'age_seconds': float,
  'calendar': {
      'unrepaired_severe': int,
      'max_adj_bp': float,
      'violation_ratio': float,
      'confirm_cycles': int
  },
  'stale': bool
}

Rules:
Start HIGH
Downgrades:
 - sources_firm == 0 => LOW
 - sources_total == 1 => HIGH->MEDIUM
 - stale => downgrade one step
 - calendar.unrepaired_severe >= confirm_cycles => downgrade one
 - calendar.max_adj_bp > CAL_ARB_MAX_ADJ_BP => downgrade one
 - calendar.violation_ratio > 0.2 => downgrade one (configurable inline)
Floor = LOW
"""
from __future__ import annotations
from core.config import settings

VIOLATION_RATIO_THRESHOLD = 0.2  # heuristic; tune later
ORDER = ["low","medium","high"]

def _downgrade(level: str) -> str:
    if level == "high":
        return "medium"
    if level == "medium":
        return "low"
    return "low"

def compute_confidence(factors: dict) -> str:
    level = "high"
    if factors.get("sources_firm", 0) == 0:
        return "low"
    if factors.get("sources_total", 0) <= 1:
        level = _downgrade(level)
    if factors.get("stale"):
        level = _downgrade(level)

    cal = factors.get("calendar") or {}
    if cal.get("unrepaired_severe", 0) >= cal.get("confirm_cycles", settings.CAL_ARB_CONFIRM_CYCLES):
        level = _downgrade(level)
    if cal.get("max_adj_bp", 0) > settings.CAL_ARB_MAX_ADJ_BP:
        level = _downgrade(level)
    if cal.get("violation_ratio", 0) > VIOLATION_RATIO_THRESHOLD:
        level = _downgrade(level)

    return level