# Calendar No‑Arbitrage Extension Design (Phase 2 Add-On)
Version: 0.1  
Date: 2025-08-20  
Owner: Architecture / Quant  
Status: Draft (Ready for Implementation)  
Scope: Introduces cross-expiry (calendar) no‑arbitrage detection, optional smoothing / repair, extended governance & confidence logic, schema additions, KPIs, API endpoints. Fully self‑contained specification to implement the feature incrementally without disrupting Phase 1 stability.

---------------------------------------------------------------------

## 1. Purpose & Rationale
Phase 1 guarantees (or penalizes) butterfly (strike) no‑arbitrage on a per‑expiry basis via SSVI constraints. It does NOT enforce calendar (term structure) no‑arbitrage: for fixed strike (or delta) the total variance W(T,K) must be non‑decreasing in maturity T. Calendar violations can mislead richness signals—e.g., shorter expiries priced above longer ones after scaling to total variance—causing false mean-reversion expectations.

Goal: Detect and optionally “repair” (smooth) cross‑expiry inconsistencies while:
- Preserving local smile shapes (minimal adjustment).
- Making adjustments auditable & confidence-aware.
- Avoiding destabilizing champion selection (post-processing stage).

---------------------------------------------------------------------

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

---------------------------------------------------------------------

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

---------------------------------------------------------------------

## 4. Data Model Extensions

### 4.1 New Tables

1. calendar_arb_flags  
Purpose: store violation instances BEFORE repair (raw detection).
```
CREATE TABLE IF NOT EXISTS calendar_arb_flags (
  id INTEGER PRIMARY KEY,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  node_key TEXT NOT NULL,          -- 'ATM','25P','25R','10P','10R','ATM+25bp' ...
  earlier_expiry TEXT NOT NULL,
  later_expiry TEXT NOT NULL,
  earlier_total_var REAL NOT NULL,
  later_total_var REAL NOT NULL,
  violation_tv REAL NOT NULL,      -- earlier_total_var - later_total_var (>0)
  violation_pct REAL NOT NULL,     -- violation_tv / earlier_total_var
  severity TEXT NOT NULL,          -- info|warn|severe
  detected_ts TEXT NOT NULL,
  repaired INTEGER NOT NULL DEFAULT 0,
  repair_id INTEGER,
  run_group_id TEXT NOT NULL,      -- unique grouping tag (currency-tenor batch timestamp)
  details_json TEXT                -- {eps:, threshold:, reason:}
);
CREATE INDEX IF NOT EXISTS idx_cal_arb_ccy_tenor ON calendar_arb_flags (ccy, tenor, detected_ts);
```

2. calendar_arb_repair  
Stores adjusted (repaired) node vols (and total vars) after isotonic smoothing.
```
CREATE TABLE IF NOT EXISTS calendar_arb_repair (
  id INTEGER PRIMARY KEY,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  node_key TEXT NOT NULL,
  expiry TEXT NOT NULL,
  raw_vol REAL NOT NULL,
  repaired_vol REAL NOT NULL,
  raw_total_var REAL NOT NULL,
  repaired_total_var REAL NOT NULL,
  adjustment_vol_bp REAL NOT NULL,    -- (repaired_vol - raw_vol)*10000 (bp of vol)
  adjustment_tv REAL NOT NULL,        -- total variance delta
  run_group_id TEXT NOT NULL,
  method TEXT NOT NULL,               -- 'isotonic_upward'
  created_ts TEXT NOT NULL,
  factors_json TEXT                   -- {monotonic_segments:, tv_order:..., penalty_weight:...}
);
CREATE INDEX IF NOT EXISTS idx_cal_repair_ccy_tenor ON calendar_arb_repair (ccy, tenor, expiry);
```

3. (Optional) calendar_arb_summary  
Aggregated daily violation metrics (for KPI support if not deriving on the fly).
```
CREATE TABLE IF NOT EXISTS calendar_arb_summary (
  id INTEGER PRIMARY KEY,
  date TEXT NOT NULL,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  nodes_checked INTEGER NOT NULL,
  violation_count INTEGER NOT NULL,
  severe_count INTEGER NOT NULL,
  avg_adjustment_vol_bp REAL,
  max_adjustment_vol_bp REAL,
  generated_ts TEXT NOT NULL
);
```

### 4.2 Column Additions (Optional / If Needed)
- smile_run: add calendar_penalty REAL DEFAULT 0 (if integrating into composite).  
  Migration snippet:
  ```
  ALTER TABLE smile_run ADD COLUMN calendar_penalty REAL NOT NULL DEFAULT 0;
  ```

- kpi_daily.metrics_json: add:
  - calendar_violation_ratio (violating node pairs / total node pairs)
  - calendar_severe_count
  - avg_calendar_adjustment_bp
  - calendar_repair_coverage_pct (percentage of violations repaired)

### 4.3 Run Group Id
run_group_id = concat(ccy, '-', tenor, '-', detection_batch_ts). All expiries for a currency-tenor processed together share this id.

---------------------------------------------------------------------

## 5. Algorithm Overview

### 5.1 Inputs
- Champion nodes for all expiries of a given currency-tenor set.
- Expiry set sorted ascending by time T_i.
- For each node_key present in all required expiries (skip node if missing in any).

### 5.2 Total Variance Calculation (Normal vols)
For normal vol σ_n and expiry T (in years): w² = σ_n² * T.  
T (ACT/365) = (expiry_date − valuation_date) / 365.  
Use consistent daycount. For intraday, instantaneous “today” treat T>0 (min floor e.g., 1/365).

### 5.3 Violation Detection
For each node_key:
- Build sequence S = [ (T_i, w²_i) ].
- For i < j ensure w²_j + ε ≥ w²_i.
- If w²_j < w²_i − ε record violation (earlier_expiry=E_i, later_expiry=E_j).

### 5.4 Severity Classification
Let v = violation_tv / max(epsilon_scale, earlier_total_var).  
| Condition | severity |
|-----------|----------|
| v < 0.5%  | info |
| 0.5% ≤ v < 1.5% | warn |
| v ≥ 1.5% | severe |

(Empirical thresholds; configurable: CAL_ARB_WARN_PCT, CAL_ARB_SEVERE_PCT.)

### 5.5 Repair (Isotonic Upward Adjustment)
Per node_key, we want monotonic non‑decreasing total variance with minimal upward adjustments only (never decrease later expiries).
Algorithm (Pool Adjacent Violators - PAV):
1. Start with sequence w²_1,...,w²_n.
2. If any w²_{i+1} < w²_i, merge blocks B_i, B_{i+1} and set their value to max(w²_i, w²_{i+1}) (or weighted average if allowing downward moves; we only allow raising later ones: set w²_{i+1} := w²_i).
3. Iterate until monotonic.
4. Convert repaired w²'_i back to repaired_vol_i = sqrt(w²'_i / T_i).
5. Adjustment per expiry: Δσ = repaired_vol − raw_vol.

We choose “upward only” so earlier maturities remain untouched (market signaling near-term risk) and longer maturities absorb repairs (industry standard conservative approach).

### 5.6 Partial Repair vs Flag Only
Feature flag CAL_ARB_REPAIR_MODE:
- off: detection only
- flag: record violations, no adjustments used in snapshot
- repair: compute & persist repaired vols; snapshot uses repaired values if ADOPT_REPAIRED=true
- shadow: compute repairs but serve raw; still gather KPIs (for evaluation)

### 5.7 Confidence Impact
If any severe violation unresolved (not repaired) for bucket expiry: degrade confidence one level for that expiry’s nodes.  
If repaired adjustments > MAX_CAL_ARB_ADJ_BP (e.g., 30 bp normal vol) or cumulative adjustments across expiries > ADJ_RATIO threshold: degrade two levels (or straight to LOW).  
Factors appended:
```
"calendar":{"violations":2,"severe":1,"adjustment_bp":12.5,"mode":"repair"}
```

### 5.8 Composite Score Integration (Optional)
Add calendar_penalty term:
calendar_penalty = Σ_node_keys Σ_violations (violation_tv_weighted) / normalization  
Update composite:
Composite = w_rmse*RMSE + w_noarb*NoArbPenalty + w_jump*JumpPenalty + w_stability*StabilityDelta + w_calendar*calendar_penalty  
Default w_calendar=0 (feature off). Gradually raise to 0.10 after evaluation.

---------------------------------------------------------------------

## 6. Pseudocode

### 6.1 Detection
```
def detect_calendar(ccy, tenor, expiries, node_keys, epsilon):
    violations = []
    for node in node_keys:
        seq = []
        for exp in expiries:
            vol = champion_node_vol(ccy, exp, tenor, node)
            if vol is None:
                seq = None; break
            T = year_fraction(today, expiry_date(exp))
            w2 = vol*vol*T
            seq.append((exp, T, w2, vol))
        if not seq: continue
        for i in range(len(seq)-1):
            for j in range(i+1, len(seq)):
                if seq[j][2] + epsilon < seq[i][2]:
                    violation_tv = seq[i][2] - seq[j][2]
                    v_pct = violation_tv / max(seq[i][2], 1e-8)
                    sev = classify(v_pct)
                    violations.append({...})
    return violations
```

### 6.2 Repair (Upward Only)
```
def repair_isotonic(seq):  # seq sorted by T: list of (exp, T, w2, vol)
    repaired = []
    prev_w2 = seq[0][2]
    repaired.append((seq[0][0], prev_w2))
    for k in range(1, len(seq)):
        w2 = seq[k][2]
        if w2 + EPS < prev_w2:
            w2 = prev_w2  # upward adjust
        prev_w2 = w2
        repaired.append((seq[k][0], w2))
    return repaired
```

### 6.3 Persistence & Confidence
```
if mode in ['flag','repair','shadow']:
  violations = detect_calendar(...)
  insert calendar_arb_flags rows
if mode in ['repair','shadow']:
  repairs = {}
  for node in node_keys:
     seq = build_seq(node)
     rep = repair_isotonic(seq)
     persist rep -> calendar_arb_repair
if mode=='repair' and adopt_repaired:
  adjust snapshot building: if repaired vol for (expiry,node_key) exists use it
update confidence factors with calendar adjustment stats
```

---------------------------------------------------------------------

## 7. Configuration Parameters

| Key | Default | Description |
|-----|---------|-------------|
| CAL_ARB_ENABLED | false | Master feature flag |
| CAL_ARB_MODE | off | off|flag|repair|shadow |
| CAL_ARB_EPS | 1e-5 | Total variance tolerance |
| CAL_ARB_WARN_PCT | 0.005 | 0.5% violation threshold (warn) |
| CAL_ARB_SEVERE_PCT | 0.015 | 1.5% severe threshold |
| CAL_ARB_REPAIR_MODE | repair | Same as CAL_ARB_MODE if duplicative (legacy compatibility) |
| CAL_ARB_ADOPT_REPAIRED | false | Use repaired vols in published metrics |
| CAL_ARB_NODE_KEYS | ATM,25P,25R,10P,10R | Node list for checks |
| CAL_ARB_MAX_ADJ_BP | 30 | Confidence degrade threshold if exceeded per node |
| CAL_ARB_W_CALENDAR | 0.0 | Calendar penalty weight in composite |
| CAL_ARB_LOG_LEVEL | info | Logging verbosity for detection cycle |

---------------------------------------------------------------------

## 8. API Extensions

### 8.1 GET /api/calendar/violations
Query: ccy (required), tenor (optional), severity (optional), active_only (default true = unrepaired severe/warn).
Response:
```
{
  "as_of":"2025-09-01T10:15:00Z",
  "currency":"EUR",
  "tenor":"10Y",
  "violations":[
     {
       "node":"ATM",
       "earlier_expiry":"3M",
       "later_expiry":"6M",
       "violation_tv":0.00215,
       "violation_pct":0.0072,
       "severity":"warn",
       "repaired":true,
       "adjustment_vol_bp":5.4
     }
  ]
}
```

### 8.2 Snapshot Augmentation
If ADOPT_REPAIRED true, snapshot cells incorporate repaired vol for level; add factor:
```
"calendar_adjusted": true,
"calendar_adj_bp": 5.4
```
If detection only, add:
```
"calendar_violation": "warn"
```

---------------------------------------------------------------------

## 9. Integration Points

| Pipeline Stage | Action |
|----------------|--------|
| After all bucket calibrations for a currency+tenor group | Run detection & (optionally) repair |
| Champion Scoring | Optionally add calendar_penalty computed after detection (requires second pass update) |
| Confidence Engine | Include calendar factors |
| KPI Job | Aggregate daily calendar stats from calendar_arb_flags & calendar_arb_repair |
| Audit Log | Entry with component='calendar_noarb' action='detect' & possibly 'repair' |

---------------------------------------------------------------------

## 10. KPI Additions (Metrics JSON)

Add fields:
| Field | Definition |
|-------|------------|
| calendar_violation_ratio | (# violating node pairs)/(total node pairs checked) |
| calendar_severe_count | Count severity=severe violations |
| avg_calendar_adjustment_bp | Mean absolute vol adjustments (repaired only) |
| calendar_repair_coverage_pct | (repaired violations)/(total violations) *100 |

Validation updates: Add numeric range checks (0–1 for ratio; non-negative for counts; adjustments ≥0).

---------------------------------------------------------------------

## 11. Confidence Rule Additions

| Condition | Downgrade |
|-----------|-----------|
| Unrepaired severe violation for bucket expiry | One level |
| Any violation with adjustment_bp > CAL_ARB_MAX_ADJ_BP | Additional level |
| > X% (config CAL_ARB_WIDE_VIOLATION_RATIO) of node_keys violated in that expiry set | One level |
| Frequent repeat (same pair 3 consecutive cycles) | Force at most MEDIUM (unless already LOW) |

Confidence factors JSON append:
```
"calendar":{"violations":3,"severe":1,"max_adj_bp":12.5,"mode":"repair","adopted":true}
```

---------------------------------------------------------------------

## 12. Migration Script Snippet (Add-On)

File: YYYYMMDD_01_calendar_noarb_extension.sql
```
BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS calendar_arb_flags (
  id INTEGER PRIMARY KEY,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  node_key TEXT NOT NULL,
  earlier_expiry TEXT NOT NULL,
  later_expiry TEXT NOT NULL,
  earlier_total_var REAL NOT NULL,
  later_total_var REAL NOT NULL,
  violation_tv REAL NOT NULL,
  violation_pct REAL NOT NULL,
  severity TEXT NOT NULL,
  detected_ts TEXT NOT NULL,
  repaired INTEGER NOT NULL DEFAULT 0,
  repair_id INTEGER,
  run_group_id TEXT NOT NULL,
  details_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_cal_arb_ccy_tenor ON calendar_arb_flags (ccy, tenor, detected_ts);

CREATE TABLE IF NOT EXISTS calendar_arb_repair (
  id INTEGER PRIMARY KEY,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  node_key TEXT NOT NULL,
  expiry TEXT NOT NULL,
  raw_vol REAL NOT NULL,
  repaired_vol REAL NOT NULL,
  raw_total_var REAL NOT NULL,
  repaired_total_var REAL NOT NULL,
  adjustment_vol_bp REAL NOT NULL,
  adjustment_tv REAL NOT NULL,
  run_group_id TEXT NOT NULL,
  method TEXT NOT NULL,
  created_ts TEXT NOT NULL,
  factors_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_cal_repair_ccy_tenor ON calendar_arb_repair (ccy, tenor, expiry);

ALTER TABLE smile_run ADD COLUMN calendar_penalty REAL NOT NULL DEFAULT 0;
COMMIT;
```

---------------------------------------------------------------------

## 13. Testing Strategy (Calendar Module)

| Test ID | Description | Type | Expected |
|---------|-------------|------|----------|
| CAL-DET-01 | Single violation detection (3M>6M ATM total variance) | Unit | 1 violation info/warn |
| CAL-DET-02 | Multiple node violations severity classification | Unit | Correct severity counts |
| CAL-ISO-01 | Isotonic repair monotonic sequence | Unit | Non-decreasing w² post repair |
| CAL-ISO-02 | No change if already monotonic | Unit | Raw == Repaired |
| CAL-CONF-01 | Severe unrepaired lowers confidence | Integration | Confidence downgraded |
| CAL-PEN-01 | calendar_penalty influences composite (weight>0) | Unit | Higher composite when violating |
| CAL-API-01 | /api/calendar/violations returns expected schema | API | 200 & JSON valid |
| CAL-KPI-01 | KPI includes calendar ratios after job runs | Integration | fields present, correct ranges |
| CAL-SHAD-01 | Mode=shadow does not alter snapshot vols | Integration | Level unchanged but flags show |
| CAL-ADOPT-01 | Mode=repair + adopt updates snapshot level | Integration | Level equals repaired_vol |
| CAL-PERF-01 | Detection across all nodes < threshold | Performance | < 25 ms per currency-tenor |

Property Tests:
- Repair never decreases any total variance vs raw sequence.
- Sum of upward adjustments minimal vs naive raising (provable via isotonic property).

Edge Cases:
- Missing a node_key for one expiry → skip that node entirely.
- Extremely short T near 0 (e.g., < 1 day): impose floor T_min = 1/365 to avoid zero total variance.
- Negative normal vol (shouldn’t happen) → reject node before processing.

---------------------------------------------------------------------

## 14. Performance Considerations
Worst-case operations:
- For each tenor: N_expiries * N_nodes comparisons ~ O(n^2 * k) if naive pairwise; optimize by only adjacent pair checks (monotonic property) for O(n*k).
Implementation:
- Adjacent check sufficient: only need w²_{i+1} >= w²_i to guarantee monotonic => complexity O(n*k).
Budget: For 4 expiries and 5 nodes trivial (<1 ms).

---------------------------------------------------------------------

## 15. Observability & Metrics

New Metrics (Prometheus style):
| Name | Type | Description |
|------|------|-------------|
| calendar_violations_total | Counter | Total violations detected |
| calendar_severe_total | Counter | Severe violations count |
| calendar_repair_adjustment_bp_sum | Counter | Cumulative bp adjustments |
| calendar_repair_adjustments_active | Gauge | Active adjustments in latest cycle |
| calendar_detection_duration_ms | Histogram | Detection runtime |
| calendar_repair_duration_ms | Histogram | Repair runtime |

Logs:
```
{"ts":"...","lvl":"INFO","evt":"calendar_detection","ccy":"EUR","tenor":"10Y","violations":3,"severe":1,"mode":"repair"}
{"ts":"...","lvl":"INFO","evt":"calendar_repair","ccy":"EUR","tenor":"10Y","max_adj_bp":7.2,"avg_adj_bp":3.1}
```

Audit:
component='calendar_noarb', action='detect' or 'repair', meta includes run_group_id, counts, hash over repaired set.

---------------------------------------------------------------------

## 16. Rollout Plan

| Phase | Mode | Goals |
|-------|------|-------|
| Phase A | CAL_ARB_ENABLED=true, mode=flag | Validate detection counts & severity thresholds |
| Phase B | mode=shadow (compute repairs, not applied) | Compare raw vs repaired on KPIs |
| Phase C | mode=repair, ADOPT_REPAIRED=false | Expose repairs via violation API, gather trust |
| Phase D | mode=repair, ADOPT_REPAIRED=true for 1 currency | Monitor stability, confidence impacts |
| Phase E | Full adoption all currencies | Possibly enable calendar_penalty weight |

Rollback: Set CAL_ARB_ENABLED=false; optionally purge new tables (keep for analysis).

---------------------------------------------------------------------

## 17. Risk Additions

| Risk ID | Description | Impact | Likelihood | Mitigation | Contingency |
|---------|-------------|--------|------------|------------|-------------|
| R16 | Over-adjustment distorting curvature | Medium | Low | Upward-only, bp cap | Disable adoption |
| R17 | False positives due to time granularity T | Low | Medium | Epsilon tolerance, T floor | Increase ε |
| R18 | Complexity in composite scoring (overweight penalties) | Medium | Low | Gradual w_calendar ramp | Set w_calendar=0 |
| R19 | Confidence whipsaw from transient violations | Medium | Medium | Require consecutive cycles before severe downgrade (config CAL_ARB_CONFIRM=2) | Increase confirm cycles |
| R20 | Additional storage growth | Low | Medium | Retain 90 days for flags/repairs | Purge older entries |

---------------------------------------------------------------------

## 18. Implementation Task Breakdown

| Task | Description | Est |
|------|-------------|-----|
| T1 | Migration script addition | 0.5d |
| T2 | Data access layer for new tables | 0.5d |
| T3 | Detection logic (adjacent check) | 0.5d |
| T4 | Repair isotonic upward implementation | 0.5d |
| T5 | Persistence & linkage (flags → repairs) | 0.5d |
| T6 | Config wiring & feature flags | 0.25d |
| T7 | Confidence integration & factors | 0.5d |
| T8 | Snapshot integration (adopt vs raw) | 0.5d |
| T9 | API /api/calendar/violations | 0.5d |
| T10 | KPI additions | 0.5d |
| T11 | Tests (unit/property/integration) | 1.5d |
| T12 | Metrics & logging | 0.25d |
| T13 | Documentation updates | 0.25d |
| T14 | Rollout scripts / toggles | 0.25d |

---------------------------------------------------------------------

## 19. Example Walkthrough

Assume tenor=10Y, expiries: 1M, 3M, 6M, 1Y
Raw champion ATM normal vols (bp): 45.0, 46.0, 45.5, 46.8
Convert to vol (decimal): 0.00450, etc. (Assume we use decimal normal vol or keep in plain vol units—consistency: internal uses standard normal vol numbers, treat them as e.g., 45 = 0.45% absolute; adapt accordingly.)
Year fractions (approx): 0.0833, 0.25, 0.5, 1.0  
Total variances:
- w²(1M)= (0.00450)² *0.0833=1.69e-06
- w²(3M)= (0.00460)² *0.25 =5.29e-06
- w²(6M)= (0.00455)² *0.5  =1.03e-05
- w²(1Y)= (0.00468)² *1.0  =2.19e-05 (Monotonic OK)

Add violation example: Suppose 6M vol = 44.0 bp (0.00440):
w²(6M)= (0.00440)² *0.5=9.68e-06 < 5.29e-06? (No—still >). To create violation, 3M bigger than 6M is allowed (monotonic requires later >= earlier; 6M is bigger, OK). To violate, choose 6M < 3M adjusted so that w²(6M) < w²(3M):
If 6M vol=40.0 bp => w²(6M)=(0.00400)² *0.5=8.00e-06 (still > 5.29e-06). Need earlier bigger than later? Wait: Condition requires w²(6M) >= w²(3M). Already satisfied. To force violation, earlier would have to be larger than later minus epsilon? Actually violation occurs if later total variance < earlier total variance.
Example: 3M vol 50 bp (0.0050), w²(3M)= (0.005)^2*0.25=6.25e-06; 6M vol 48 bp (0.0048), w²(6M)= (0.0048)^2*0.5=1.152e-05 >6.25e-06 still monotonic. Need later smaller; pick 6M vol 42 bp:
w²(6M)= (0.0042)^2*0.5=8.82e-06 >6.25e-06 still monotonic. Make 1Y vol extremely low: 44 bp:
w²(1Y)= (0.0044)^2*1=1.94e-05 > previous. Hard to violate with realistic monotonic upward scaling; demonstration: Suppose 1Y vol 30 bp:
w²(1Y)= (0.0030)^2*1=9e-06 < 1.03e-05 (6M) => violation between 6M and 1Y:
violation_tv = 1.03e-05 - 9e-06 = 1.3e-06
violation_pct ≈ 12.6% (severe)

Repair sets w²(1Y)' = w²(6M)=1.03e-05 → new vol_1Y' = sqrt(1.03e-05 /1) = 0.00321 (32.1 bp). Adjustment = +2.1 bp ( upward? Wait downward needed but downward not allowed; since we only raise later expiries we cannot fix by lowering earlier; thus approach sets w²(1Y) up to earlier w²(6M) if later was below earlier? Actually raising from 9e-06 to 1.03e-05 => vol from 30 bp to 32.1 bp). Calendar arbitrage resolved.

Confidence:
- severe violation repaired with +2.1 bp (<30 bp) thus degrade none if config requires unrepaired severe to degrade; maybe optional minor degrade due to adjustment magnitude threshold.

---------------------------------------------------------------------

## 20. Edge Case Handling Summary

| Edge Case | Strategy |
|-----------|----------|
| Missing expiry in mid-sequence | Skip that node_key or treat as break; only check contiguous subsequences. |
| T very small (<1 day) | Use T_floor (1/365). |
| Vol extremely low (near 0) | If w²_i < EPS_VAR (e.g. 1e-8) ignore violation comparisons using it as base (avoid division). |
| Duplicate expiry (data anomaly) | Log warning skip later duplicate. |
| Negative vol (bad data) | Filter earlier in pipeline; do not calendar process. |
| Node present only subset of expiries | Exclude from detection; log once per cycle. |
| All monotonic but within noise | No flags due to epsilon threshold. |

---------------------------------------------------------------------

## 21. Implementation Order Guidance
1. Migration + config.
2. Detection (mode=flag).
3. KPI integration (detection metrics).
4. /api/calendar/violations.
5. Repair logic (shadow).
6. Confidence integration.
7. Snapshot adoption.
8. (Optional) scoring calendar_penalty.
9. Final metrics & docs.

---------------------------------------------------------------------

## 22. Backward Compatibility
- Phase 1 pipelines unchanged when CAL_ARB_ENABLED=false.
- Added smile_run.calendar_penalty defaults 0, so existing queries unaffected.
- Snapshot schema extended only when adoption active (additive, not breaking).

---------------------------------------------------------------------

## 23. Removal / Disable Procedure
Set CAL_ARB_ENABLED=false; no detection cycles; existing tables remain (historical analysis). To purge:
```
DELETE FROM calendar_arb_flags;
DELETE FROM calendar_arb_repair;
```
(Optional) remove calendar_penalty by ignoring column.

---------------------------------------------------------------------

## 24. Security / Audit
- No new sensitive data.
- Additional audit entries ensure traceability of repairs (hash across (ccy, tenor, run_group_id, concatenated repaired_total_vars) to detect tampering).

---------------------------------------------------------------------

## 25. Open Decisions
| ID | Question | Options | Proposed Default |
|----|----------|---------|------------------|
| CD1 | Upward-only vs bidirectional isotonic | Upward-only / bidirectional | Upward-only |
| CD2 | Severity thresholds absolute vs pct | pct / absolute / hybrid | pct (0.5%,1.5%) |
| CD3 | Include calendar_penalty in composite early? | immediate / delayed | delayed (Stage D) |
| CD4 | Confidence multi-cycle confirm | 1 / 2 / 3 cycles | 2 cycles |
| CD5 | Adoption mode trigger | manual toggle / auto threshold | manual toggle |
| CD6 | Node set for detection | delta nodes only / plus offsets | delta only Phase 2 |

---------------------------------------------------------------------

## 26. Summary
Calendar no‑arb adds systematic cross-expiry validation & optional repair, preserving trust in curvature & term structure analytics. This design supplies all schema, algorithmic, configuration, KPI, API, observability, and rollout details necessary for an incremental, low-risk implementation.

(End of Calendar No‑Arb Extension Design v0.1)