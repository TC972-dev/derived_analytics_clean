# Calendar No‑Arbitrage Extension Design (Phase 2 Add-On)
Version: 0.1  
Date: 2025-08-20  
Owner: Architecture / Quant  
Status: Draft (Ready for Implementation)  
Scope: Introduces cross-expiry (calendar) no‑arbitrage detection, optional smoothing / repair, extended governance & confidence logic, schema additions, KPIs, API endpoints. Fully self‑contained specification to implement the feature incrementally without disrupting Phase 1 stability.

---------------------------------------------------------------------

## 1. Purpose & Rationale
Phase 1 guarantees (or penalizes) butterfly (strike) no‑arbitrage on a per‑expiry basis via SSVI constraints. It does NOT enforce calendar (term structure) no‑arbitrage: for fixed strike (or delta) the total variance W(T,K) must be non‑decreasing in maturity T. Calendar violations can mislead richness signals—e.g., shorter expiries priced above longer ones after scaling to total variance—causing false mean-reversion expectations.

Goal: Detect and optionally "repair" (smooth) cross‑expiry inconsistencies while:
- Preserving local smile shapes (minimal adjustment).
- Making adjustments auditable & confidence-aware.
- Avoiding destabilizing champion selection (post-processing stage).

## 2. Definitions

| Term | Definition |
|------|------------|
| Total Variance (Normal) | w² = (σ_n)² * T, where σ_n is normal vol, T in years (ACT/365). |
| Calendar Arbitrage | Exists if ∃ K (or delta node) with w²(T₂,K) < w²(T₁,K) − ε for T₂ > T₁. |
| Node Grid (Calendar Check) | Use champion delta nodes: {10P, 25P, ATM (50), 25R, 10R}. Optional offset nodes included if available. |
| Violation Magnitude | Δw² = w²(T₁,K) − w²(T₂,K) (positive when violating). |
| Repair | Minimal upward isotonic adjustment of w² sequence to restore monotonicity. |
| Raw vs Repaired Vol | Raw champion node vol vs adjusted post‑calendar repair vol. |

Tolerance ε (config CAL_ARB_EPS) allows ignoring numerical noise (< e.g. 1e-5 absolute total variance units).

## 3. Functional Requirements (Extension)

| ID | Requirement | Type | Priority |
|----|-------------|------|----------|
| CARB-01 | Detect calendar violations per currency-tenor across ordered expiries for all delta nodes. | Detect | Must |
| CARB-02 | Persist violations with severity classification & per-node diagnostics. | Persist | Must |
| CARB-03 | Provide optional smoothing (repair) using isotonic regression on total variance per node. | Repair | Should |
| CARB-04 | Store repaired vols & deltas (if changed) in new table; link to original run(s). | Persist | Should |
| CARB-05 | Integrate calendar_penalty into composite scoring (optional weight). | Scoring | Could |
| CARB-06 | Degrade confidence where unrepaired severe violations remain. | Confidence | Must |
| CARB-07 | KPI additions: calendar_violation_ratio, avg_calendar_adjustment_bp. | KPI | Must |
| CARB-08 | API endpoint to list active violations & adjustments. | API | Should |
| CARB-09 | Snapshot API can optionally reflect repaired vols (feature flag). | API | Must |
| CARB-10 | Full audit trail: adjustments hashed & logged. | Audit | Must |
| CARB-11 | Feature flag to toggle detection, then repair, then publication. | Ops | Must |
| CARB-12 | Backtest mode to run detection on historical stored surfaces (idempotent). | Tooling | Should |

## 4. Data Model Extensions

### 4.1 New Tables

1. **calendar_arb_flags**: Store violation instances BEFORE repair (raw detection).
2. **calendar_arb_repair**: Store adjusted (repaired) node vols after isotonic smoothing.
3. **calendar_arb_summary**: Aggregated daily violation metrics (optional).

### 4.2 Column Additions
- **smile_run**: Add calendar_penalty REAL DEFAULT 0
- **kpi_daily.metrics_json**: Add calendar KPI fields

### 4.3 Run Group ID
Format: `{ccy}-{tenor}-{detection_batch_ts}`

## 5. Algorithm Overview

### 5.1 Total Variance Calculation
For normal vol σ_n and expiry T (in years): w² = σ_n² * T

### 5.2 Violation Detection
For each node_key:
- Build sequence S = [ (T_i, w²_i) ]
- For i < j ensure w²_j + ε ≥ w²_i
- If w²_j < w²_i − ε record violation

### 5.3 Severity Classification
| Condition | Severity |
|-----------|----------|
| v < 0.5%  | info |
| 0.5% ≤ v < 1.5% | warn |
| v ≥ 1.5% | severe |

### 5.4 Repair (Isotonic Upward Adjustment)
Pool Adjacent Violators (PAV) algorithm with upward-only constraint.

## 6. Configuration Parameters

| Key | Default | Description |
|-----|---------|-------------|
| CAL_ARB_ENABLED | false | Master feature flag |
| CAL_ARB_MODE | off | off\|flag\|repair\|shadow |
| CAL_ARB_EPS | 1e-5 | Total variance tolerance |
| CAL_ARB_WARN_PCT | 0.005 | 0.5% violation threshold |
| CAL_ARB_SEVERE_PCT | 0.015 | 1.5% severe threshold |
| CAL_ARB_ADOPT_REPAIRED | false | Use repaired vols in snapshots |
| CAL_ARB_MAX_ADJ_BP | 30 | Max adjustment threshold |
| CAL_ARB_W_CALENDAR | 0.0 | Calendar penalty weight |

## 7. API Extensions

### 7.1 GET /api/calendar/violations
Query calendar violations with filtering and pagination.

### 7.2 Snapshot Augmentation
Include calendar metadata in snapshot responses.

## 8. Integration Points

| Pipeline Stage | Action |
|----------------|--------|
| After calibrations | Run detection & repair |
| Champion Scoring | Add calendar_penalty |
| Confidence Engine | Include calendar factors |
| KPI Job | Aggregate calendar stats |
| Audit Log | Record calendar events |

## 9. Performance Considerations
- **Complexity**: O(n×k) where n=expiries, k=nodes
- **Target**: <25ms per currency-tenor group
- **Optimization**: Adjacent pair checks only

## 10. Rollout Plan

| Phase | Mode | Goals |
|-------|------|-------|
| Phase A | mode=flag | Validate detection |
| Phase B | mode=shadow | Compare raw vs repaired |
| Phase C | mode=repair, ADOPT_REPAIRED=false | Expose repairs |
| Phase D | mode=repair, ADOPT_REPAIRED=true | Monitor stability |
| Phase E | Full adoption | Enable penalty weight |

## 11. Risk Additions

| Risk ID | Description | Mitigation |
|---------|-------------|------------|
| R16 | Over-adjustment distorting curvature | Upward-only, bp caps |
| R17 | False positives from time granularity | Epsilon tolerance |
| R18 | Overweight calendar penalty | Gradual weight ramp |
| R19 | Confidence whipsaw | Multi-cycle confirmation |
| R20 | Storage growth | 90-day retention |

## 12. Implementation Tasks

| Task | Description | Estimate |
|------|-------------|----------|
| T1 | Migration script | 0.5d |
| T2 | Data access layer | 0.5d |
| T3 | Detection logic | 0.5d |
| T4 | Repair implementation | 0.5d |
| T5 | Persistence & linkage | 0.5d |
| T6 | Config wiring | 0.25d |
| T7 | Confidence integration | 0.5d |
| T8 | Snapshot integration | 0.5d |
| T9 | API endpoint | 0.5d |
| T10 | KPI additions | 0.5d |
| T11 | Tests | 1.5d |
| T12 | Metrics & logging | 0.25d |

**Total Estimate**: 6.5 days

## 13. Testing Strategy

| Test ID | Description | Type |
|---------|-------------|------|
| CAL-DET-01 | Violation detection | Unit |
| CAL-ISO-01 | Isotonic repair | Unit |
| CAL-CONF-01 | Confidence integration | Integration |
| CAL-API-01 | API endpoint | API |
| CAL-PERF-01 | Performance | Performance |

## 14. Backward Compatibility
- Phase 1 unchanged when CAL_ARB_ENABLED=false
- Additive schema changes only
- Optional feature activation

## 15. Summary
Calendar no‑arbitrage extension provides systematic cross-expiry validation with optional repair, preserving trust in term structure analytics through incremental, low-risk implementation.

(End of Calendar No‑Arb Extension Design v0.1)
