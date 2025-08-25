@@
-## Limitations (Demo)
-- Simplified normal SABR approximation (replace with full Hagan normal).
-- Only three delta points (ATM, 25P, 25R) reduces curvature fidelity.
-- No calendar arbitrage or full density positivity checks yet.
+## Full Hagan Normal Implementation (Update)
+The demo now uses a Hagan (2002) normal SABR approximation (beta=0) with analytic partial derivatives for alpha, rho, nu to accelerate convergence (L-BFGS-B). Remaining simplifications:
+- Limited strike set (ATM, 25P, 25R) constrains curvature
+- No calendar-arbitrage smoothing yet
+- Density positivity not rigorously validated across extreme wings