# Diagnostics & Governance – Demo

Components:
- Scorecard table (champion/challenger) with composite scores, RMSE difference, gap.
- Models supported: SABR (Hagan normal) and SSVI (optional challenger).

Champion Selection:
- Composite = 0.5*RMSE + 0.3*NoArb + 0.2*Jump (SABR only)
- Lowest composite -> champion
- Gap = challenger_composite - champion_composite

Flags (future):
- Flip frequency
- Large RMSE divergence
- Parameter jump anomalies

Roadmap:
- Add historical flip timeline
- Ensemble blending metrics
- Arbitrage density trace