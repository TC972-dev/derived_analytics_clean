# Architecture v0.2 Addendum: Calendar No‑Arbitrage Extension

This addendum supplements the full architecture document with calendar no‑arbitrage specifics; defer to [Calendar Extension Design](../specifications/calendar-extension-design.md) for exhaustive details. Below are integration diffs:

## A1. New Modules
| Module | Responsibility |
|--------|----------------|
| calendar.detect | Build total variance sequences, detect violations |
| calendar.repair | Apply isotonic upward repair |
| calendar.store | Persistence (flags, repairs) |
| calendar.api | /api/calendar/violations endpoint handler |
| calendar.metrics | Prometheus counters/histograms |
| calendar.kpi | Compute calendar KPI aggregates |

## A2. Updated Pipeline
Calibration (per expiry) → All expiries for tenor collected → Calendar detection+repair (if enabled) → Confidence update → Snapshot build (raw or repaired) → KPI (EOD includes calendar metrics).

## A3. Config Additions
See extension Section 7 (environment variables). Integrate via core.config.

## A4. Data Model Increments
Run migration YYYYMMDD_01_calendar_noarb_extension.sql before enabling detection.

## A5. Confidence Engine Patch
Add calendar evaluation step after existing downgrade logic:
```
if calendar_module.enabled:
  cal_ctx = calendar_factors(bucket)
  if cal_ctx.unrepaired_severe >= confirm_cycles:
      downgrade()
  if cal_ctx.max_adj_bp > MAX_CAL_ARB_ADJ_BP:
      downgrade()
  factors['calendar'] = cal_ctx.to_dict()
```

## A6. Snapshot Builder Patch
If ADOPT_REPAIRED:
- Retrieve repaired_vol for node→ derive metric levels (ATM etc.) from repaired champion nodes.
Else:
- Attach flags (calendar_violation, calendar_adjustment_bp=0 if none).

## A7. Composite Scoring (Optional)
Upon enabling w_calendar>0:
1. After detection produce calendar_penalty per run (aggregate violation severities affecting that expiry).
2. Update smile_run.calendar_penalty and recompute composite before persisting final champion flag (may require temporary in-memory runs array).
3. Audit recalculated composite with calendar component.

## A8. Metrics / Logging
Emit detection & repair logs; integrate histogram timers in detection paths.

## A9. Testing Hooks
Add fixtures for synthetic "violating" surfaces:
- Construct decreasing total variance sequence for one node.
- Validate detection count & repaired monotonic property.

## A10. Rollout Flags
Environment gating:
- CAL_ARB_ENABLED
- CAL_ARB_MODE
- CAL_ARB_ADOPT_REPAIRED
- CAL_ARB_W_CALENDAR

Ensure dynamic reload (optional) or require restart (simpler first pass).

(End Addendum)
