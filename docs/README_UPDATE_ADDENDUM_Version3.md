@@
-New Modules:
+New Modules / Enhancements:
 - SABR calibration (services/sabr.py)
 - Basis analytics (services/basis.py)
 - CMS proxy regression (services/cms.py)
+- Curve forward extraction (services/curve.py)
+- Maturity parser (core/util_maturity.py)
+- Hagan normal SABR with analytic derivatives (services/smile_models/hagan_normal.py integrated)
+- SSVI challenger (services/ssvi.py) + champion selection orchestrator (services/smile_calibrator.py)
+- Diagnostics scorecard UI (DiagnosticsScorecards.tsx)
+- Basis detail modal & CMS residual sparkline