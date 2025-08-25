# Ensemble Blend Module – Updated (Node-Derived Skew & Curvature)

Change Summary (Refactor):
- Skew (25RR) and Curvature (25BF) now computed from *blended delta node vols* instead of blending precomputed model-level skew/curvature.
- Ensures internal consistency when new delta nodes (10D/90D) are added or when models differ in node interpolation.

Delta Node Selection Hierarchy:
- ATM: prefer '50D', fallback 'ATM'.
- 25Δ payer: prefer '25D', fallback '25P', else interpolate between nearest deltas in delta space, else fallback ATM.
- 25Δ receiver: prefer '75D', fallback '25R', else interpolate, else fallback ATM.

Formulas:
- Skew (25RR) = vol_25D − vol_75D
- Curvature (25BF) = 0.5 * (vol_25D + vol_75D) − vol_50D

Blending Steps:
1. Retrieve SABR & SSVI node grids (interpolated nodes must be inserted prior).
2. For each model:
   - Extract (vol25, vol75, vol50) applying preference + interpolation.
   - Derive model skew/curvature from those vols (for dispersion only).
3. Compute weights (softmax or inverse-RMSE) subject to min_weight, dominance_cap.
4. Blend vols at each required delta:
   blended_volΔ = Σ_i w_i * volΔ_i
5. Compute blended skew & curvature from blended vols.
6. Dispersion metrics:
   - Dispersion for each derived metric via weighted variance across constituent model derived values.
7. Confidence:
   - Downgrade if relative ATM dispersion exceeds ENSEMBLE_DISAGREE_Z_CAP.
   - If single model present, note 'single_model' in rationale.

Rationale & Audit:
- rationale_json now records node selection rationale per model (direct, interpolated, fallback ATM) and preference lists.
- provenance_hash incorporates blended ATM/skew/curvature only (node-level provenance available via smile_nodes for each model run).

Edge Cases:
- Missing all required delta nodes → attempt interpolation.
- If interpolation impossible (insufficient node diversity), fallback ATM for missing wing(s) and note fallback.
- If both wings fallback to ATM, skew=0, curvature=0 (confidence may be downgraded downstream by dispersion = 0 & few_sources condition).

Future Enhancements:
- Add wing smoothing / arbitrage-consistent interpolation for missing nodes.
- Incorporate ensemble node publication (dedicated ensemble_nodes table) for direct UI rendering of blended surface.
- Regime adaptive weighting (change softmax temperature on volatility shock days).