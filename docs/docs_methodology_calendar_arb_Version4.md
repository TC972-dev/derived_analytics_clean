# Calendar Arbitrage Scanner – Demo

Rule:
For fixed (ccy, tenor), total variance w(T) = σ_ATM(T)^2 * T must be non-decreasing in maturity T_short < T_long.

Implementation:
- After calibrations, scan adjacent expiries.
- Violation if w_short > w_long (threshold 1e-6).
- Severity by difference (bp of total variance):
  - <1 bp: info
  - 1–3 bp: warn
  - >3 bp: major

Penalty:
calendar_penalty_for_bucket returns penalty = min(0.05 * violations_count, 0.25) included in composite weighting.

Future:
- Multi-delta total variance check (w(k,T) monotonic envelopes).
- Maturity smoothing (optional convex optimization).