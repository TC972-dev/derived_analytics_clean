import math
from typing import Sequence

def exp_symmetric_decay(seconds: float, half_life: float) -> float:
    if half_life <= 0:
        return 1.0
    return 0.5 ** (seconds / half_life)

def black_to_normal_approx(f: float, k: float, sigma_black: float, t: float) -> float:
    # Simple approximation; stable near ATM
    if t <= 0:
        return 0.0
    if abs(f - k) < 1e-8:
        return sigma_black * f
    d1 = (math.log(f/k) + 0.5 * sigma_black**2 * t) / (sigma_black * math.sqrt(t))
    # Fallback: Use differential relation dC/dσ_B ~ vega ≈ f * sqrt(t)
    return sigma_black * (f + k) / 2.0  # crude but stable for demo

def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))

def mean_std(values: Sequence[float]):
    n = len(values)
    if n == 0:
        return 0.0, 0.0
    m = sum(values)/n
    var = sum((x-m)**2 for x in values)/(n if n < 2 else n-1)
    return m, math.sqrt(max(var, 1e-8))