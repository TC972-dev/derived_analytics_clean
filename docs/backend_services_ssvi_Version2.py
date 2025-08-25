"""
SSVI calibration (simple) for total variance w(k) = a + b[ rho (k-m) + sqrt((k-m)^2 + sigma^2 ) ]
Normal vol approximation: sigma_n ≈ sqrt(w(k))/sqrt(t)
This is a DEMO calibration with basic penalty-based arbitrage safeguarding.
"""
from __future__ import annotations
import math, json, random, sqlite3
import numpy as np
from scipy.optimize import minimize
from core.config_extended import settings
from core.util_maturity import parse_expiry_to_years
from services.curve import forward_rate

def ssvi_total_variance(a,b,rho,m,sigma, k):
    return a + b*( rho*(k-m) + math.sqrt( (k-m)**2 + sigma**2 ) )

def ssvi_normal_vol(params, k, t):
    a,b,rho,m,sigma = params
    w = ssvi_total_variance(a,b,rho,m,sigma,k)
    if w <= 1e-12:
        w = 1e-12
    return math.sqrt(w/t)

def no_butterfly_penalty(params, t):
    a,b,rho,m,sigma = params
    pen = 0.0
    if b < 0: pen += 1e2 * (-b)
    if sigma <= 0: pen += 1e2 * (1 - sigma)
    if abs(rho) >= 1: pen += 50 * (abs(rho)-0.999)
    # Additional gatheral condition rough: b * (1 + abs(rho)) < 4
    if b*(1+abs(rho)) > 4:
        pen += (b*(1+abs(rho)) - 4)*10
    if a < 0: pen += 10*(-a)
    return pen

def calibrate_ssvi(ccy, expiry, tenor, strikes, target_vols):
    t = parse_expiry_to_years(expiry)
    if t <= 0: t = 0.5
    f = forward_rate(ccy, expiry, tenor)
    ks = [ (k - f) for k in strikes ]  # use log-moneyness approx: for normal small f shift
    # initial guess
    a0 = 0.01
    b0 = 0.3
    rho0 = 0.0
    m0 = 0.0
    sigma0 = 0.1
    y = target_vols

    def obj(x):
        a,b,rho,m,sigma = x
        if sigma <= 0: return 1e6
        total = 0.0
        for ki, vol in zip(ks,y):
            mv = ssvi_normal_vol((a,b,rho,m,sigma), ki, t)
            total += (mv - vol)**2
        total /= max(len(ks),1)
        total += no_butterfly_penalty((a,b,rho,m,sigma), t)
        return total

    bounds = [
        (1e-6, 2.0),     # a
        (1e-6, 5.0),     # b
        (-0.999,0.999),  # rho
        (-0.5,0.5),      # m
        (1e-4, 2.0)      # sigma
    ]
    res = minimize(obj, [a0,b0,rho0,m0,sigma0], method="L-BFGS-B", bounds=bounds, options={"maxiter":300})
    if not res.success:
        return None
    a,b,rho,m,sigma = res.x
    rmse = math.sqrt(obj(res.x))
    # noarb penalty re-evaluated separate
    noarb = no_butterfly_penalty((a,b,rho,m,sigma), t)
    return dict(a=a,b=b,rho=rho,m=m,sigma=sigma,rmse=rmse,noarb=noarb, t=t, forward=f)