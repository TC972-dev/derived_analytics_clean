# Demo Methodology Overview (MOCK DATA WARNING)

All numerical outputs are synthetic, generated to mimic plausible ranges.  
Modules:
- SABR: simplified normal approximation calibration.
- Basis: synthetic spreads (cap/floor, futures replication).
- CMS Proxy: regression on mock factor series.
- Confidence: rule-based.

Transition Plan:
1. Replace synthetic quote generator with vendor feed adapter.
2. Validate parameter distributions vs historical real data.
3. Introduce SSVI challenger & ensemble governance.
4. Add calendar arbitrage scanner and refined basis hedging.

Audit:
- Each run persists parameters & inputs hash for reproducibility (demo-level).

Disclaimer:
NOT INVESTMENT ADVICE. FOR INTERNAL DEMONSTRATION ONLY.