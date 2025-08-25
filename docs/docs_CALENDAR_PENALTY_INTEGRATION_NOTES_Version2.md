# Calendar Penalty Integration & Metric Recomputation (Implementation Notes)

This addendum documents the code additions delivered in this patch.

## 1. Metric Recomputation (services/compute.py)
Replaces prior bp-adjust approximation with direct recomputation:
- Pull champion run_id per bucket.
- Load raw node vols (smile_nodes).
- Load repaired vols (calendar_arb_repair) if feature adoption is enabled (CAL_ARB_ENABLED && CAL_ARB_ADOPT_REPAIRED && MODE in {repair,shadow}).
- Merge repaired over raw and recompute:
  - ATM = vol['ATM']
  - Skew (25RR) = vol['25R'] - vol['25P']
  - Curvature (25BF) = 0.5*(vol['25R'] + vol['25P']) - vol['ATM']
- Day-over-day change uses stored prior metric_history value (audit-friendly). Adopted current level may differ from stored one; decision: we do NOT insert adjusted metric_history rows yet (Phase 2: optional adjusted_metric_history table).
- Adds snapshot stats.calendar_adopted flag.

## 2. Calendar Penalty Scoring (governance/calendar_penalty.py)
- After detection/repair, unresolved violations (repaired=0) for which an expiry appears as later_expiry accumulate violation_pct.
- Penalty capped by CAL_PENALTY_CAP (default 0.10).
- If CAL_ARB_W_CALENDAR > 0:
  - For latest run_ts group for each expiry, update:
      calendar_penalty = summed_violation_pct
      composite_score += w_calendar * calendar_penalty
  - Champion reselection performed if multi-model run group.
  - Champion flip alert payload emitted via injected alert callback.

## 3. Updated Calendar Job (jobs/calendar_job.py)
- Integrates apply_calendar_penalties_for_tenor after detection & optional repair.
- Accepts alert callback to propagate flips (wire to existing alert emitter).

## 4. Makefile & CI
- Added Makefile with targets: install, install-dev, lint, format, typecheck, test, ci.
- Added requirements-dev.txt (pytest, mypy, ruff).
- Added pyproject.toml (ruff & mypy config) + mypy.ini (for IDE compatibility).
- GitHub Actions workflow (.github/workflows/ci.yml) runs lint, typecheck, tests.

## 5. Configuration
New optional env:
- CAL_PENALTY_CAP (default 0.10) — caps summed violation_pct per expiry.
Weight:
- CAL_ARB_W_CALENDAR (0.0 disables penalty integration).

## 6. Champion Flip Alert Integration
calendar_penalty module expects `alert_cb(payload)` (payload includes reason=calendar_penalty_flip).
Wire this to existing alert creation logic (e.g., create smile_alerts row & audit entry).

## 7. Future Enhancements
- Persist adjusted metric_history rows (audit of adopted vs raw).
- Extend penalty formula to weight violations by node importance (ATM heavier).
- Include calendar penalty component in scoring_components_json for transparency.
- Confidence engine to ingest calendar factors (severe unresolved violations downgrade).
- Additional KPI fields: calendar_penalty_avg, calendar_flip_count.

(End)