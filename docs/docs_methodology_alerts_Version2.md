# Alert Types – Current (Demo)

| Alert Type | Source Module | Trigger | Severity Logic |
|------------|---------------|---------|----------------|
| CHAMPION_FLIP | Governance | Model champion change | info / warn if frequent |
| MODEL_DIVERGENCE | Ensemble | |vol_model_max - vol_model_min| exceeds thresholds at ATM / 25D / 75D | warn / major |
| CALENDAR_ARB | Calendar Scanner | w_short > w_long total variance | info/warn/major by bp breach |
| ARBITRAGE_FAIL | Calibration | Butterfly / density failure | warn/major based on magnitude |
| STALE_BUCKET | Health | Data age > threshold | info |
| PARAM_JUMP | Calibration | Parameter jump > configured | warn/major by ratio |

MODEL_DIVERGENCE Thresholds:
- ATM: ENSEMBLE_DIVERGENCE_THRESH_ATM (default 0.15 nvol)
- Wings (25D/75D): ENSEMBLE_DIVERGENCE_THRESH_WING (default 0.25 nvol)
- Escalate to 'major' if diff ≥ ENSEMBLE_DIVERGENCE_ALERT_SEVERITY2 (default 0.35 nvol)

Future:
- Add skew divergence (difference in derived skew) relative threshold
- Add curvature divergence