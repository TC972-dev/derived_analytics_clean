# Basis Analytics – Demo Methodology (MOCK DATA)

Two basis types:
1. Swaption vs Cap/Floor ATM
2. Swaption vs Futures-Hedged replication

## Swaption vs Cap/Floor
- Swaption ATM normal vol (from metric_history).
- Cap/Floor Black vol simulated, converted to normal via approximate black_to_normal_approx().
- basis_bp = (swaption_vol_normal - capfloor_vol_normal) * 10000.

## Futures-Hedged
- Synthetic coverage factor (0.7–0.9) * swaption vol → replicated_vol.
- basis_bp = (swaption_vol_normal - replicated_vol)*10000
- coverage% stored in inputs_json.

## Rolling Statistics
- Rolling mean/std (CONFIG.BASIS.rolling_days) produce z-score if std > 0.5 bp.

## Quality Flags
- coverage < coverage_invalid => invalid
- coverage < coverage_warn => sparse

## Demo Limitations
- Simplistic conversions & replication (no curve DV01).
- Random noise patterns may not reflect real distributions.

## Future
- Implement proper Black→Normal using forward & annuity.
- Actual futures hedge optimization (regression on historical returns).