@@
 New Modules:
 - SABR calibration (services/sabr.py)
 - Basis analytics (services/basis.py)
 - CMS proxy regression (services/cms.py)
 - Extended config (core/config_extended.py)
 - Jobs & scheduler for periodic runs
 - Diagnostics & additional endpoints
+- Logging configuration (logging_config.py) with separate calibration log channel
+- Enhanced SABR calibration now uses scipy.optimize.minimize (L-BFGS-B) if SciPy is available; falls back to manual refinement otherwise
+- Proper normal-model delta → strike mapping for payer/receiver 25Δ (core/util_option_math.py) in calibration
 
@@ Usage
 3. Wait for scheduled jobs (2–5 mins) or trigger manually:
    from services.sabr import calibrate_surface; calibrate_surface()
@@
 Frontend:
 - Richness heatmaps (existing)
+- Basis panel (BasisPanel.tsx) showing latest basis snapshots
+- CMS proxy panel (CMSPanel.tsx) with regression betas & residual z
+- Unified dashboard tabs (DashboardTabs.tsx)