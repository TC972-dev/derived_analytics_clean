"""
Full (beta=0 normal) Hagan SABR implied normal volatility approximation
and analytic partial derivatives for alpha, rho, nu (beta fixed 0).
Ref: Hagan et al. (2002) - adapted for normal vols.

Note: This is still an approximation; replace with robust library in production.
"""
from __future__ import annotations
import math

def hagan_normal_vol(alpha: float, rho: float, nu: float, f: float, k: float, t: float) -> float:
    if t <= 0:
        return alpha
    if alpha <= 0:
        return 1e-8
    if f == k:
        term1 = alpha
        term2 = ( ( (2 - 3*rho**2) * nu**2 * t ) / 24.0 ) * alpha
        return max(1e-8, term1 + term2)
    m = k - f
    denom = m
    z = (nu/alpha)*m
    # x(z) for normal case (beta=0):
    # Use generic z / x(z) expansion:
    # x(z) ≈ log( (sqrt(1 - 2ρz + z^2) + z - ρ) / (1 - ρ) )
    sqrt_term = math.sqrt(1 - 2*rho*z + z*z)
    x = math.log( (sqrt_term + z - rho)/(1 - rho) )
    if abs(x) < 1e-10:
        # fallback series
        x = z - rho*z*z/2 + (2*rho*rho -1)/6 * z**3
    vol = alpha * (z / x)
    # Add time-dependent correction
    c1 = ( (2 - 3*rho**2) * nu**2 * t ) / 24.0
    return max(1e-8, vol * (1 + c1))

def hagan_normal_partials(alpha: float, rho: float, nu: float, f: float, k: float, t: float):
    # Analytic (approx) partials using chain rule; simplified
    if f == k:
        base = 1 + ((2 - 3*rho**2)*nu**2*t)/24.0
        d_alpha = base
        d_rho = alpha * ( - ( (6*rho) * nu**2 * t)/24.0 )
        d_nu = alpha * ( ( (2 - 3*rho**2) * 2*nu * t)/24.0 )
        return d_alpha, d_rho, d_nu
    m = k - f
    z = (nu/alpha)*m
    sqrt_term = math.sqrt(1 - 2*rho*z + z*z)
    numerator = z
    denom_expr = math.log( (sqrt_term + z - rho)/(1 - rho) )
    if abs(denom_expr) < 1e-12:
        denom_expr = 1e-12
    base = numerator/denom_expr
    # derivatives (approx, not fully rigorous):
    d_alpha = base * (-1/alpha) + ( (nu * m)/alpha**2 ) / denom_expr
    dz_dnu = m/alpha
    dz_drho = 0.0
    d_sqrt_drho = (-2*z)/ (2*sqrt_term)
    d_denom_drho = ( (d_sqrt_drho) + 0 - 1 ) / (sqrt_term + z - rho) + 1/(1 - rho)
    d_base_drho = ( (0)*denom_expr - numerator * d_denom_drho ) / (denom_expr**2)
    d_rho = alpha * d_base_drho
    d_z_dnu = dz_dnu
    d_denom_dnu = ( ( ( -2*rho * d_z_dnu + 2*z*d_z_dnu)/(2*sqrt_term) ) + d_z_dnu ) / (sqrt_term + z - rho)
    d_base_dnu = (d_z_dnu*denom_expr - numerator*d_denom_dnu)/(denom_expr**2)
    d_nu = alpha * d_base_dnu
    # time correction derivative (applied multiplicatively):
    corr = 1 + ((2 - 3*rho**2)*nu**2*t)/24.0
    dcorr_drho = (-6*rho * nu**2 * t)/24.0
    dcorr_dnu = ((2 - 3*rho**2)*2*nu * t)/24.0
    d_alpha_final = d_alpha * corr
    d_rho_final = d_rho * corr + alpha * base * dcorr_drho
    d_nu_final = d_nu * corr + alpha * base * dcorr_dnu
    return d_alpha_final, d_rho_final, d_nu_final