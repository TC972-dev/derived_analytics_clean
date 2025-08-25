# Ensemble Blend Module – Node Publication & Divergence Alerts (Update)

## New Additions
1. Blended Delta Nodes Table (`smile_ensemble_nodes`)
   - Stores blended normal vols at standardized deltas: 10D, 25D, 50D, 75D, 90D.
   - Includes per-node dispersion (weighted std across constituent model node vols).
   - Constituents JSON: list of {model, vol} for transparency.

2. Node-Level Divergence Alerts
   - Alert Type: `MODEL_DIVERGENCE` (inserted into `smile_alerts`).
   - Evaluated on core deltas: ATM (50D), 25D, 75D.
   - Thresholds (configurable via environment):
     - ENSEMBLE_DIVERGENCE_THRESH_ATM (default 0.15 nvol)
     - ENSEMBLE_DIVERGENCE_THRESH_WING (default 0.25 nvol)
     - Severity escalates if diff exceeds ENSEMBLE_DIVERGENCE_ALERT_SEVERITY2 (default 0.35 nvol).
   - Alert details_json includes: point, delta, diff, threshold, models[].

3. Direct Metric Derivation from Blended Nodes
   - Skew = vol_25D − vol_75D
   - Curvature = 0.5*(vol_25D + vol_75D) − vol_50D
   - Ensures reproducibility: UI or downstream systems can recompute skew/curvature from published node set.

## Rationale
- Publishes the minimal reproducible set needed for external validation and audit.
- Divergence alerts expose model disagreement early, enabling governance overrides before misleading RV signals propagate.

## Confidence Interaction
- Existing ensemble confidence rules remain; potential future enhancement: automatically downgrade to "low" if any major divergence alert active for bucket.

## Future Enhancements
- Publish full blended strike grid (interpolation across strikes, not just deltas).
- Historical dispersion trend for regime detection.
- Adaptive thresholds (wider in stressed volatility regimes).

## Migration Summary
- New table: `smile_ensemble_nodes`
- No schema change required for alerts; new alert_type value utilized.

## Config Keys (Added)
| Key | Purpose | Default |
|-----|---------|---------|
| PUBLISH_ENSEMBLE_NODES | Enable/disable node persistence | true |
| ENSEMBLE_DIVERGENCE_THRESH_ATM | ATM absolute nvol divergence threshold | 0.15 |
| ENSEMBLE_DIVERGENCE_THRESH_WING | Wing (25D/75D) divergence threshold | 0.25 |
| ENSEMBLE_DIVERGENCE_ALERT_SEVERITY2 | Escalation threshold | 0.35 |

## Validation Checklist
- Node rows appear after calibration + interpolation + ensemble job.
- Recompute skew/curvature from nodes matches stored blended metrics (tolerance < 1e-6).
- Alert triggers when manual perturbation pushes model ATM vols apart beyond threshold.