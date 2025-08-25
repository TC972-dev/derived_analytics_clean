"""
Mock par curve & forward extraction service.
For demo: Maintains a simple yield curve (annualized zero rates) and derives
approx forward for (expiry, tenor) using simple average of segment rates.

In production: Replace with bootstrapped discount curve.
"""
from __future__ import annotations
import math, random, sqlite3, datetime
from core.config_extended import settings
from core.util_maturity import parse_expiry_to_years, parse_tenor_to_years

_seeded = False
_curve_cache: dict[str,list[tuple[float,float]]] = {}  # ccy -> list of (T, zero_rate)

def _seed_curve(ccy: str):
    global _seeded
    random.seed(settings.RNG_SEED + hash(ccy) % 1000)
    pillars = [0.25,0.5,1,2,3,5,7,10,15,20,30]
    base = 0.02 + (hash(ccy) % 50)/10000.0
    arr=[]
    for T in pillars:
        # gentle upward or hump
        shock = random.uniform(-0.0005,0.0005)
        slope = 0.0004 * math.log1p(T)
        arr.append((T, base + slope + shock))
    _curve_cache[ccy]=arr

def _ensure_curve(ccy: str):
    if ccy not in _curve_cache:
        _seed_curve(ccy)

def zero_rate(ccy: str, T: float) -> float:
    _ensure_curve(ccy)
    arr = _curve_cache[ccy]
    if T <= arr[0][0]:
        return arr[0][1]
    for i in range(1,len(arr)):
        if T <= arr[i][0]:
            (T1,r1),(T2,r2)=arr[i-1],arr[i]
            w=(T-T1)/(T2-T1)
            return r1 + (r2-r1)*w
    return arr[-1][1]

def forward_rate(ccy: str, expiry: str, tenor: str) -> float:
    # approximate forward underlying swap rate for expiry/tenor
    start = parse_expiry_to_years(expiry)
    length = parse_tenor_to_years(tenor)
    end = start + length
    # simple average zero difference approximation
    r_start = zero_rate(ccy, start if start>0 else 0.0001)
    r_end = zero_rate(ccy, end)
    # crude forward: (R_end*end - R_start*start)/(end-start)
    try:
        fwd = (r_end*end - r_start*start)/(end - start)
    except ZeroDivisionError:
        fwd = r_end
    return max(-0.02, min(0.15, fwd))