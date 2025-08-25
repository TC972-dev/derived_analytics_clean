## Enhancements (2025-08-21)
- SSVI now calibrated off actual multi-delta quotes (delta10/25 payer & receiver) where available.
- SSVI jump penalty (temporal smoothing) via SSVI_JUMP_LAMBDA.
- Composite champion weights configurable via env (COMPOSITE_W_*).
- Calendar arbitrage scanner detects monotonic total variance violations; penalty integrated.
- Interpolated extended delta grid nodes (10D/25D/ATM/75D/90D) stored in smile_nodes (is_interpolated=1).
- Ensemble blending (SABR + SSVI) with weights_json & dispersion diagnostics in smile_ensemble table.