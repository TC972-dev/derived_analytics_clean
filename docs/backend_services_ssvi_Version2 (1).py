import math, json, sqlite3, random
import numpy as np
from scipy.optimize import minimize
from core.config_extended import settings
from core.util_maturity import parse_expiry_to_years
from services.curve import forward_rate
import datetime

def _fetch_multi_delta_quotes(ccy, expiry, tenor):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    kinds = ["atm","delta25_payer","delta25_receiver","delta10_payer","delta10_receiver"]
    data={}
    for k in kinds:
        row=con.execute("""
          SELECT level, ts, firm FROM quotes
          WHERE ccy=? AND expiry=? AND tenor=? AND kind=?
          ORDER BY ts DESC LIMIT 1
        """,(ccy,expiry,tenor,k)).fetchone()
        if row: data[k]=dict(level=row["level"], firm=row["firm"])
    con.close()
    return data

def _prev_ssvi_params(ccy, expiry, tenor):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    row=con.execute("""
      SELECT params_json FROM smile_run
      WHERE ccy=? AND expiry=? AND tenor=? AND model='ssvi'
      ORDER BY run_ts DESC LIMIT 1
    """,(ccy,expiry,tenor)).fetchone()
    con.close()
    if not row: return None
    pj=json.loads(row["params_json"])
    return pj

def ssvi_total_variance(a,b,rho,m,sigma,k):
    return a + b*( rho*(k-m) + math.sqrt((k-m)**2 + sigma**2) )

def ssvi_normal_vol(params,k,t):
    a,b,rho,m,sigma=params
    w=ssvi_total_variance(a,b,rho,m,sigma,k)
    return math.sqrt(max(w,1e-12)/t)

def no_butterfly_penalty(params):
    a,b,rho,m,sigma=params
    pen=0.0
    if b<0: pen += 10*(-b)
    if sigma<=0: pen += 10*(1-sigma)
    if abs(rho)>=1: pen += 50*(abs(rho)-0.999)
    if b*(1+abs(rho))>4:
        pen += (b*(1+abs(rho))-4)*5
    if a<0: pen += 5*(-a)
    return pen

def ssvi_jump_penalty(prev, curr):
    if not prev: return 0.0
    vec_prev=[prev.get(k) for k in ("a","b","rho","m","sigma")]
    vec_curr=[curr[i] for i in range(5)]
    return settings.SSVI_JUMP_LAMBDA * sum((vec_curr[i]-vec_prev[i])**2 for i in range(5))

def calibrate_ssvi(ccy, expiry, tenor):
    quotes=_fetch_multi_delta_quotes(ccy,expiry,tenor)
    if "atm" not in quotes:
        return None
    fwd = forward_rate(ccy,expiry,tenor)
    t = parse_expiry_to_years(expiry)
    if t<=0: t=0.5
    # Build strike approximations from deltas (simplified: treat delta quote vol as at fwd ± shift)
    # In production: invert normal delta precisely.
    strike_map=[]
    atm_vol=quotes["atm"]["level"]/100.0
    # Synthetic mapping: smaller delta => further wing offset
    def wing_offset(delta):
        return 0.01 if delta==25 else 0.02
    for label in ["delta25_payer","delta25_receiver","delta10_payer","delta10_receiver"]:
        if label in quotes:
            vol = quotes[label]["level"]/100.0
            if "payer" in label:
                k = fwd + wing_offset(10 if "10" in label else 25)
            else:
                k = fwd - wing_offset(10 if "10" in label else 25)
            strike_map.append((k,vol, 1.0 if quotes[label]["firm"] else 0.7))
    # Ensure at least 3 points
    if len(strike_map) < 2:
        # fallback to synthetic tiny wings
        strike_map.append((fwd+0.01, atm_vol*1.02, 0.5))
        strike_map.append((fwd-0.01, atm_vol*0.98, 0.5))
    ks=[fwd]; vs=[atm_vol]; ws=[1.5]
    for k,v,w in strike_map:
        ks.append(k); vs.append(v); ws.append(w)
    ks=np.array(ks); vs=np.array(vs); ws=np.array(ws)
    prev=_prev_ssvi_params(ccy,expiry,tenor)
    if prev:
        x0=[prev["a"],prev["b"],prev["rho"],prev["m"],prev["sigma"]]
    else:
        x0=[0.01,0.3,0.0,0.0,0.1]

    def obj(x):
        a,b,rho,m,sigma=x
        if sigma<=0: return 1e6
        w_err=0.0
        for ki, target, wt in zip(ks,vs,ws):
            mv=ssvi_normal_vol(x, ki-fwd, t)
            w_err += wt*(mv-target)**2
        w_err /= max(ws.sum(),1)
        nb = no_butterfly_penalty(x)
        jp = ssvi_jump_penalty(prev,x)
        return w_err + nb + jp

    bounds=[(1e-6,2.0),(1e-6,5.0),(-0.999,0.999),(-0.5,0.5),(1e-4,2.0)]
    res=minimize(obj,x0,method="L-BFGS-B",bounds=bounds,options={"maxiter":300})
    if not res.success:
        return None
    a,b,rho,m,sigma=res.x
    # Recompute base error & penalties separately for diagnostics
    base_err=0.0
    for ki,target,wt in zip(ks,vs,ws):
        mv=ssvi_normal_vol(res.x, ki-fwd, t)
        base_err += wt*(mv-target)**2
    base_err/=max(ws.sum(),1)
    nb=no_butterfly_penalty(res.x)
    jp=ssvi_jump_penalty(prev,res.x)
    rmse=math.sqrt(max(base_err,0))
    return dict(a=a,b=b,rho=rho,m=m,sigma=sigma,rmse=rmse,noarb=nb,jump=jp,forward=fwd,t=t,
                n_points=len(ks))