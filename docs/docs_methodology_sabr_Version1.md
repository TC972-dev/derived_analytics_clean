# SABR (Normal, Beta Fixed) – Demo Methodology (MOCK DATA)

Status: Demo Only (synthetic quotes).  
Future: Replace simplified normal SABR approximation with full Hagan normal formula; add SSVI challenger.

## Inputs
- Quote kinds: atm, payer25, receiver25 (synthetic).
- Beta fixed per tenor (default 0).

## Objective
Minimize:
Σ_i w_i (σ_model(K_i) − σ_quote_i)^2 + λ_smooth * SmoothPenalty(α,ρ,ν) + λ_jump * ||θ_t − θ_{t-1}||²

Weights w_i = recency_decay * firmness_factor (demo: wings implicitly lowered by fewer quotes).

## Parameters
- α (alpha) > 0
- ρ (rho) ∈ [-0.9,0.9]
- ν (nu) ∈ [0.05,2.0]
- β fixed (0.0 demo)

## Multi-Start
Seeds: previous params (if any), heuristic, random draws (up to CONFIG.SABR.max_multi_start).

## Arbitrage / Sanity
Crude density sanity: sample strike grid; vol bounds (0,5). Failing => arb score > 0.

## Outputs
- smile_run: params_json {alpha,rho,nu,beta}, rmse, composite_score, champion=1
- smile_nodes: ATM, 25P, 25R nodes.

## Confidence
Later integrated with parameter jump & RMSE thresholds.

## Limitations (Demo)
- Uses simplified implied vol approximation (not full Hagan).
- Limited strikes (3 points) => curvature conservative.
- No calendar arbitrage checks yet.

## Real Data Integration Plan
- Expand strike set (interpolate / gather multi-delta quotes).
- Full Hagan normal SABR formula + analytic gradients.
- SSVI challenger with arbitrage-free constraints.