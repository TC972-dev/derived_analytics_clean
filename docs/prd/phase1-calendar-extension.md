# PRD v0.5 Addendum: Calendar No‑Arbitrage Extension

Adds new FRs (CARB-01 … CARB-12), KPIs (calendar_violation_ratio, calendar_severe_count, avg_calendar_adjustment_bp, calendar_repair_coverage_pct), and risks (R16–R20). See extension design doc [Calendar Extension Design](../specifications/calendar-extension-design.md) for full specification (this addendum summarizes only PRD deltas).

## New Functional Requirements
(See Section 3 of extension design for details.)
| FR ID | Summary | Priority |
|-------|---------|----------|
| CARB-01 | Detect calendar violations | Must |
| CARB-02 | Persist violations | Must |
| CARB-03 | Repair via isotonic upward | Should |
| CARB-04 | Persist repaired vols | Should |
| CARB-05 | Calendar penalty scoring | Could |
| CARB-06 | Confidence integration | Must |
| CARB-07 | KPI additions | Must |
| CARB-08 | Violations API | Should |
| CARB-09 | Snapshot adoption flag | Must |
| CARB-10 | Audit logging repairs | Must |
| CARB-11 | Feature flags & modes | Must |
| CARB-12 | Backtest detection tool | Should |

## KPI Additions
Add to metrics_json schema (Phase 2): see extension design Section 10.

## Risk Register Additions
| ID | Category | Description | Mitigation |
|----|----------|-------------|------------|
| R16 | Modeling | Over-adjustment distorts term structure | Upward-only repair + bp caps |
| R17 | Data | False violation due to T granularity | Epsilon tolerance & T floor |
| R18 | Governance | Overweight calendar penalty | Progressive weight ramp |
| R19 | Confidence | Whipsaw from transient flags | Multi-cycle confirmation |
| R20 | Storage | Table growth | Retain 90 days + purge job |

(End Addendum)
