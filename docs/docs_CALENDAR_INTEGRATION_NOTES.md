# Calendar No‑Arb Integration Notes (Code Stub Follow-Up)

Artifacts Added:
1. services/compute.py – Snapshot builder with adoption logic.
2. jobs/scheduler.py – Mock calibration + calendar cycle runner.
3. app.py – FastAPI entrypoint mounting calendar router (if available).
4. calendar/* modules – Previously added detection/repair/store/api/metrics/kpi.
5. tests/* – Detection, repair, and snapshot adoption tests.

Integration TODOs (Production Hardening):
- Replace mock calibration with real SABR/SSVI pipeline populating metric_history & champion nodes.
- Implement precise recomputation of skew (25RR) and curvature (25BF) from repaired node vols rather than bp deltas.
- Add confidence downgrade logic reading unrepaired severe violations (currently placeholder).
- Add calendar_penalty contribution to composite scoring (smile_run.calendar_penalty).
- Introduce proper logging + metrics instrumentation in detection/repair steps.
- Add migration management to CI (verify calendar extension migration applied before tests).
- Wire KPI job to use calendar.kpi.calendar_kpi_fragment().

Flags Recap:
- CAL_ARB_ENABLED (bool)
- CAL_ARB_MODE: off|flag|repair|shadow
- CAL_ARB_ADOPT_REPAIRED (bool) – Only meaningful in repair or shadow modes (shadow collects repair data but does not adopt if False).

Rollback:
Disable by setting CAL_ARB_ENABLED=false (existing tables remain; snapshot stops adjusting).

(End)