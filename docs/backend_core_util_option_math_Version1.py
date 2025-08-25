"""
Normal model helper formulas for delta <-> strike mapping & inverse CDF.
Simplified; for demo accuracy is sufficient. Replace with robust implementations for production.
"""
import math
from functools import lru_cache

SQRT_2PI = math.sqrt(2 * math.pi)

def _phi(z: float) -> float:
    return math.exp(-0.5 * z * z) / SQRT_2PI

def _Phi(z: float) -> float:
    # Abramowitz-Stegun approximation
    t = 1 / (1 + 0.2316419 * abs(z))
    a = (0.319381530, -0.356563782, 1.781477937, -1.821255978, 1.330274429)
    poly = ((((a[4]*t + a[3])*t + a[2])*t + a[1])*t + a[0]) * t
    val = 1 - _phi(z) * poly
    return val if z >= 0 else 1 - val

@lru_cache(maxsize=2048)
def _Phi_inv(p: float) -> float:
    # Peter J. Acklam approximation
    if p <= 0 or p >= 1:
        raise ValueError("p in (0,1)")
    a = [ -3.969683028665376e+01,  2.209460984245205e+02,
          -2.759285104469687e+02,  1.383577518672690e+02,
          -3.066479806614716e+01,  2.506628277459239e+00 ]
    b = [ -5.447609879822406e+01,  1.615858368580409e+02,
          -1.556989798598866e+02,  6.680131188771972e+01,
          -1.328068155288572e+01 ]
    c = [ -7.784894002430293e-03, -3.223964580411365e-01,
          -2.400758277161838e+00, -2.549732539343734e+00,
           4.374664141464968e+00,  2.938163982698783e+00 ]
    d = [ 7.784695709041462e-03,  3.224671290700398e-01,
          2.445134137142996e+00,  3.754408661907416e+00 ]
    plow = 0.02425
    phigh = 1 - plow
    if p < plow:
        q = math.sqrt(-2*math.log(p))
        return (((((c[0]*q + c[1])*q + c[2])*q + c[3])*q + c[4])*q + c[5]) / \
               ((((d[0]*q + d[1])*q + d[2])*q + d[3])*q + 1)
    if p > phigh:
        q = math.sqrt(-2*math.log(1-p))
        return -(((((c[0]*q + c[1])*q + c[2])*q + c[3])*q + c[4])*q + c[5]) / \
                ((((d[0]*q + d[1])*q + d[2])*q + d[3])*q + 1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r + a[1])*r + a[2])*r + a[3])*r + a[4])*r + a[5])*q / \
           (((((b[0]*r + b[1])*r + b[2])*r + b[3])*r + b[4])*r + 1)

def normal_call_delta(f: float, k: float, sigma_n: float, t: float) -> float:
    if sigma_n <= 0 or t <= 0:
        return 0.5 if k == f else (1.0 if k < f else 0.0)
    d = (f - k) / (sigma_n * math.sqrt(t))
    return _Phi(d)

def strike_from_call_delta(f: float, delta: float, sigma_n: float, t: float) -> float:
    # Invert delta = Phi((f-k)/(sigma*sqrt(t))) => k = f - sigma*sqrt(t)*Phi^{-1}(delta)
    z = _Phi_inv(delta)
    return f - sigma_n * math.sqrt(t) * z

def payer_25d_strike(f: float, atm_vol: float, t: float) -> float:
    # For payer (call) 25Δ
    return strike_from_call_delta(f, 0.25, atm_vol, t)

def receiver_25d_strike(f: float, atm_vol: float, t: float) -> float:
    # Receiver 25Δ (put). Put delta ≈ -Phi(-d). For symmetric normal model, we use call delta 0.75 mirror.
    return strike_from_call_delta(f, 0.75, atm_vol, t)