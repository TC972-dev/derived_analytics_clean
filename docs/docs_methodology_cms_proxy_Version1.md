# CMS Proxy Regression – Demo Methodology (MOCK DATA)

Structure: EUR CMS 10y-2y vs selected swaption factors.

## Data
- Synthetic CMS series (length ~window_days + buffer).
- Factor series: first N (CONFIG.CMS.max_factors) tenors.

## Regression
OLS: y = Xβ + ε with ridge floor λ=1e-6.

Store:
- betas_json {tenors:[...], betas:[...]}
- residual, residual_z, r2

Flags:
- r2 < CONFIG.CMS.r2_min => unstable
- |residual_z| > thresholds -> cheap/rich (UI not implemented yet in this demo).

## Limitations
- Synthetic correlations; no convexity refinement.
- Single structure only.

## Future
- Add convexity-adjusted CMS calculation.
- Multi-structure support & factor selection by historical correlation.