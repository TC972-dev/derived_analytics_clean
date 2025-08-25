# Ensemble Blend Module – Demo

Inputs:
- Latest SABR and SSVI champion-calibration runs per bucket (within freshness window).
- Metrics: ATM, 25RR (skew), 25BF (curvature), model diagnostics (RMSE, no-arb, jump, calendar penalty embedded in composite already).

Weighting:
- method=softmax: w_i = exp(-RMSE_i / τ) / Σ exp(-RMSE_j / τ)
- Bounds & caps: min_weight, dominance_cap.
- method=inverse_rmse: w_i ∝ 1/(RMSE_i + ε)

Dispersion:
- Weighted variance per metric; high relative dispersion triggers confidence downgrade.

Outputs:
- smile_ensemble row: blended_atm, blended_skew, blended_curvature, weights_json, dispersion_json, confidence.

Future Enhancements:
- Include third model (e.g., local vol or neural net).
- Regime adaptive τ.
- Dispersion-fed alerting.