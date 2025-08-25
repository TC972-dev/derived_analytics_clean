# SSVI Smile Calibration – Demo (Added)

Formula:
w(k) = a + b[ ρ (k - m) + sqrt((k - m)^2 + σ^2) ], total variance.
Normal vol: σ_n(k) ≈ sqrt(w(k))/sqrt(t).

Calibration:
- Objective: Minimize RMSE(k) + Penalty(no-arb)
- Bounds: a>0, b>0, |ρ|<1, σ>0, |m|≤0.5 (demo)
- No-arb penalty terms:
  - b(1+|ρ|) <= 4
  - a >= 0
  - σ > 0
Weights: Uniform (demo) – replace with liquidity & recency weighting when real strike set available.

Champion Logic:
- Compare composite scores vs SABR:
  composite = 0.5*RMSE + 0.3*noarb_pen + 0.2*jump_pen
- SABR jump_pen presently active; SSVI jump_pen = 0 (Phase 1).

Limitations:
- Minimal strike set synthesized from SABR baseline
- No calendar dimension smoothing
- Variance floors to avoid sqrt domain issues

Future:
- Integrate real multi-strike quotes
- Implement proper butterfly density checks (second derivative test)
- Introduce parameter regularization across maturities (temporal smoothness)