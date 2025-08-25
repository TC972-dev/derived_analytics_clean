# Confidence Model – Demo (MOCK DATA)

Inputs:
- sources (synthetic count)
- rmse (SABR fit)
- parameter jump
- stale flag

Rules:
- Start High.
- Downgrade to Medium: few_sources OR rmse_warn OR jump_warn.
- Low: rmse_crit OR jump_crit OR stale.

Config Keys:
- CONF_MULTI_SOURCE_MIN
- CONF_RMSE_WARN / CONF_RMSE_CRIT
- CONF_JUMP_WARN / CONF_JUMP_CRIT
- CONF_STALE_SECONDS

Future:
- Include model disagreement (SABR vs SSVI).
- Include dispersion of residuals & arbitrage penalties.