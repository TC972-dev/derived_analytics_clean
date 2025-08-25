@@
-## Multi-Start
-Seeds: previous params (if any), heuristic, random draws (up to CONFIG.SABR.max_multi_start).
+## Multi-Start & Optimizer
+Seeds: previous params (if any), heuristic, random draws (up to CONFIG.SABR.max_multi_start).
+Each seed refined via SciPy L-BFGS-B (if installed) with bounds:
+  alpha ∈ [min_alpha, ∞), rho ∈ [−0.9, 0.9], nu ∈ [0.05, 2.0]
+Fallback manual gradient loop if SciPy absent.
 
@@
-## Limitations (Demo)
-- Uses simplified implied vol approximation (not full Hagan).
-- Limited strikes (3 points) => curvature conservative.
-- No calendar arbitrage checks yet.
+## Limitations (Demo)
+- Simplified normal SABR approximation (replace with full Hagan normal).
+- Only three delta points (ATM, 25P, 25R) reduces curvature fidelity.
+- No calendar arbitrage or full density positivity checks yet.
+  
+## Delta → Strike Mapping
+25Δ payer / receiver strikes derived using normal call delta inversion:
+  k = f − σ_N √t Φ^{-1}(Δ_call)
+Receiver 25Δ uses mirror delta (0.75 call delta) in normal model for put equivalence.