# Calendar No-Arbitrage Extension (Implementation Notes)

This document summarizes how to work with the stub modules added for the calendar no-arb feature.

## Modules
- calendar/detect.py: violation detection (adjacent monotonic total variance checks).
- calendar/repair.py: upward-only isotonic repair of total variance sequences.
- calendar/store.py: persistence helpers for violations and repairs.
- calendar/api.py: FastAPI router exposing /api/calendar/violations.
- calendar/metrics.py: simple counters (replace with Prometheus integration later).
- calendar/kpi.py: helper to produce KPI fragment for daily metrics.
- jobs/calendar_job.py: coordinator invoked after calibrations per currency-tenor.

## Enabling the Feature
1. Apply migration:
   sqlite3 ./data/workbench.sqlite < backend/migrations/20250820_01_calendar_noarb_extension.sql
2. Set environment variables (example):
   CAL_ARB_ENABLED=true
   CAL_ARB_MODE=flag
3. Restart backend.

Modes:
- off: no detection or repair
- flag: detect & store violations only
- shadow: detect + compute repairs, do not adopt repaired vols
- repair: detect + compute repairs; adoption depends on CAL_ARB_ADOPT_REPAIRED

Adoption:
- Set CAL_ARB_ADOPT_REPAIRED=true to allow snapshot logic (once integrated) to use repaired vols.

## Integration Hooks (To Implement)
- Provide get_node_vol(ccy, expiry, tenor, node_key) returning (vol, run_id).
- Provide year_fraction_func(expiry_code) returning float years.
- Call run_calendar_cycle(ccy, tenor, settings.EXPIRIES, get_node_vol, year_fraction_func) after each full calibration cycle for that tenor.

## KPI Integration
In existing KPI job: