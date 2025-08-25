# GitHub Issue List - Phase 1 Functional Domains

This document outlines a set of proposed GitHub issues, with one issue per reverse-engineered functional domain for Phase 1 of the Derived Analytics project. Each issue provides a title, a brief description, and relevant labels.

---

## Issue 1: Implement Richness Calculation & Snapshot Delivery

**Title**: Implement Richness Calculation & Snapshot Delivery
**Labels**: `feature`, `backend`, `api`, `phase1`
**Description**:
This issue covers the implementation of the core richness calculation and its delivery via a snapshot API endpoint. This includes:
- Computing ATM / Skew (25RR) / Curvature (25BF) per (ccy, expiry, tenor).
- Maintaining rolling 21-day mean & standard deviation, and producing z-scores clamped to [-3,3].
- Exposing the calculated richness data via a `GET /api/richness` endpoint, including confidence and freshness metadata.

---

## Issue 2: Implement Confidence & Staleness Logic

**Title**: Implement Confidence & Staleness Logic
**Labels**: `feature`, `backend`, `logic`, `phase1`
**Description**:
This issue focuses on developing the logic for classifying data confidence and determining staleness. This includes:
- Classifying data as High / Medium / Low confidence based on source, freshness, and model agreement.
- Marking data as stale if its last update is older than `FRESHNESS_SECONDS`.

---

## Issue 3: Implement Smile Calibration & Governance

**Title**: Implement Smile Calibration & Governance
**Labels**: `feature`, `backend`, `model`, `phase1`
**Description**:
This issue covers the implementation of smile calibration for SABR and SSVI models, along with the associated governance logic. This includes:
- Calibrating SABR & SSVI models per bucket.
- Scoring models based on RMSE, no-arbitrage, and jump penalty to produce a composite score.
- Electing a champion model vs. challenger, and persisting calibration runs (`smile_run`) and published grids (`smile_nodes`).
- Emitting `smile_alerts` for champion flips or large score gap changes.

---

## Issue 4: Implement Metric History Persistence

**Title**: Implement Metric History Persistence
**Labels**: `feature`, `backend`, `persistence`, `phase1`
**Description**:
This issue focuses on persisting historical metric levels for time-series analysis.
- Appending today's calculated levels to the `metric_history` table, adhering to immutability principles.
- Utilizing this history for rolling statistics and day-over-day change calculations.

---

## Issue 5: Implement Correlation Monitoring

**Title**: Implement Correlation Monitoring
**Labels**: `feature`, `backend`, `analytics`, `phase1`
**Description**:
This issue covers the implementation of correlation monitoring for selected metric pairs.
- Maintaining a `correlation_cache` with rolling windows (e.g., 21-day / 30-day baseline).
- Triggering `correlation_divergence_alerts` upon threshold breaches (based on delta correlation or historical z-score).

---

## Issue 6: Implement Basis Analytics

**Title**: Implement Basis Analytics
**Labels**: `feature`, `backend`, `analytics`, `phase1`
**Description**:
This issue involves implementing the calculation and persistence of basis analytics.
- Computing swaption versus replication (cap/floor or futures) to produce a `basis_snapshot`.
- Storing the `basis_snapshot` with a calculated z-score and quality flag.

---

## Issue 7: Implement CMS Regression

**Title**: Implement CMS Regression
**Labels**: `feature`, `backend`, `analytics`, `phase1`
**Description**:
This issue focuses on implementing CMS regression analysis.
- Regressing CMS tenor volatility on explanatory factors.
- Storing `betas_json`, `residual_z`, and status of the regression.

---

## Issue 8: Implement Elasticity Scenarios

**Title**: Implement Elasticity Scenarios
**Labels**: `feature`, `backend`, `analytics`, `api`, `phase1`
**Description**:
This issue covers the implementation of elasticity scenario processing and persistence.
- Persisting user-requested shock scenarios (driver, shock, estimated delta) referencing a `base_run_id`.
- Implementing the `/api/elasticity/run` POST endpoint.

---

## Issue 9: Implement Event Studies

**Title**: Implement Event Studies
**Labels**: `feature`, `backend`, `analytics`, `phase1`
**Description**:
This issue involves implementing the framework for event studies.
- Utilizing `event_definitions` and `event_outcomes` to measure pre/post changes and `abnormal_move_z` around defined events.

---

## Issue 10: Implement KPI Daily Aggregation

**Title**: Implement KPI Daily Aggregation
**Labels**: `feature`, `backend`, `monitoring`, `phase1`
**Description**:
This issue focuses on aggregating and persisting daily Key Performance Indicators (KPIs).
- Summarizing success rates, alert ratios, stale bucket ratios, and other relevant metrics into the `kpi_daily` table.

---

## Issue 11: Implement Audit & Lineage

**Title**: Implement Audit & Lineage
**Labels**: `feature`, `backend`, `governance`, `phase1`
**Description**:
This issue covers the implementation of the audit and lineage tracking system.
- Creating `audit_log` entries for each analytic action.
- Linking audit entries to `smile_run` input sets via hash references.

---

## Issue 12: Implement Data Retention & Purge

**Title**: Implement Data Retention & Purge
**Labels**: `feature`, `backend`, `data-management`, `phase1`
**Description**:
This issue focuses on enforcing data retention policies.
- Implementing a purge job to enforce defined retention windows for various tables as per the Data Retention & Purge Policy.

---
