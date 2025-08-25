# Configuration Reference (Environment Variables)

| Key | Default | Description |
|-----|---------|-------------|
| RNG_SEED | 12345 | Deterministic mock series |
| ROLLING_DAYS | 21 | Rolling window for richness |
| SABR_LAMBDA_SMOOTH | 0.05 | Smoothness penalty |
| SABR_LAMBDA_JUMP | 0.02 | Jump penalty weight |
| SABR_RECENCY_HALF_LIFE_SEC | 7200 | Weight half-life |
| SABR_WING_GAMMA | 1.2 | Wing attenuation exponent |
| SABR_MULTI_START | 4 | Multi-start attempts |
| SABR_ARB_GRID_POINTS | 31 | Arbitrage sampling strikes |
| SABR_ARB_TOL | 0.0005 | Arbitrage tolerance |
| BASIS_ROLLING_DAYS | 21 | Basis z-score window |
| BASIS_Z_INFO | 0.8 | Info threshold |
| BASIS_Z_WARN | 1.3 | Warning threshold |
| BASIS_COVERAGE_WARN | 0.7 | Low coverage |
| BASIS_COVERAGE_INVALID | 0.5 | Invalid coverage |
| CMS_WINDOW_DAYS | 30 | CMS regression window |
| CMS_MAX_FACTORS | 5 | Max factors |
| CMS_R2_MIN | 0.6 | R² unstable threshold |
| CMS_RESID_Z_MILD | 1.0 | Mild residual z |
| CMS_RESID_Z_STRONG | 1.5 | Strong residual z |
| CONF_STALE_SECONDS | 1800 | Stale age |
| CONF_MULTI_SOURCE_MIN | 2 | Sources needed high |
| CONF_RMSE_WARN | 0.50 | RMSE medium threshold |
| CONF_RMSE_CRIT | 0.80 | RMSE low threshold |
| CONF_JUMP_WARN | 0.10 | Jump medium |
| CONF_JUMP_CRIT | 0.20 | Jump low |

Add environment overrides in `.env`.