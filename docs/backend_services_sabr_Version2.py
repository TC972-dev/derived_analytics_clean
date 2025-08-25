import json, math, random, time, logging
from typing import Optional
import sqlite3
import numpy as np
from core.config_extended import settings
from core.util_math import clamp
from core.util_option_math import payer_25d_strike, receiver_25d_strike
logger = logging.getLogger("calibration")

try:
    from scipy.optimize import minimize
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    logger.warning("scipy not available; fallback to manual gradient loop for SABR calibration.")

def normal_sabr_implied(alpha: float, beta: float, rho: float, nu: float, f: float, k: float, t: float) -> float:
    if t <= 0:
        return alpha
    if abs(f - k) < 1e-12:
        # ATM approximation (normal)
        return alpha * (1 + 0.25 * (2 - 3 * rho**2) * (nu**2) * t)
    m = k - f
    base = alpha
    skew_term = rho * nu * m / max(alpha, 1e-8)
    curv_term = (nu**2) * m**2 / (24 * max(alpha, 1e-8)**2)
    return max(1e-6, base * (1 + 0.5 * skew_term + curv_term))

def bucket_quotes(con, ccy, expiry, tenor):
    cur = con.execute("""
        SELECT kind, level, ts, firm FROM quotes
        WHERE ccy=? AND expiry=? AND tenor=? 
        ORDER BY ts DESC LIMIT 100
    """,(ccy,expiry,tenor))
    rows = cur.fetchall()
    out={}
    for r in rows:
        k = r["kind"]
        out.setdefault(k, []).append(dict(level=r["level"], ts=r["ts"], firm=r["firm"]))
    return out

def arbitrage_check(params, beta, f, t):
    alpha,rho,nu = params
    grid = settings.SABR.arb_grid_points
    for m in range(grid):
        k = f + (m - grid//2)*0.005
        v = normal_sabr_implied(alpha,beta,rho,nu,f,k,t)
        if not (0 < v < 5):
            return 1.0
    return 0.0

def smoothness_penalty(alpha,rho,nu):
    return 0.01*(rho**2 + nu**2)

def jump_penalty(prev_params, params):
    if not prev_params:
        return 0.0
    return settings.SABR.lambda_jump * sum((params[i]-prev_params[i])**2 for i in range(3))

def manual_refine(alpha,rho,nu,beta,f,t,targets):
    lr=0.1
    for _ in range(60):
        base_loss = sabr_target_loss(alpha,rho,nu,beta,f,t,targets)
        def part(idx,delta):
            a,rh,nv=alpha,rho,nu
            if idx==0: a=max(settings.SABR.min_alpha,alpha+delta)
            if idx==1: rh=clamp(rho+delta,*settings.SABR.param_rho_bounds)
            if idx==2: nv=clamp(nu+delta,*settings.SABR.param_nu_bounds)
            return sabr_target_loss(a,rh,nv,beta,f,t,targets)
        dalpha=(part(0,1e-4)-base_loss)/1e-4
        drho  =(part(1,1e-4)-base_loss)/1e-4
        dnu   =(part(2,1e-4)-base_loss)/1e-4
        alpha -= lr*dalpha
        rho   -= lr*drho
        nu    -= lr*dnu
        alpha = max(settings.SABR.min_alpha, alpha)
        rho = clamp(rho,*settings.SABR.param_rho_bounds)
        nu  = clamp(nu,*settings.SABR.param_nu_bounds)
    return alpha,rho,nu

def sabr_target_loss(alpha,rho,nu,beta,f,t,targets):
    loss=0.0
    for k, vol_target, w in targets:
        mv = normal_sabr_implied(alpha,beta,rho,nu,f,k,t)
        loss += w*(mv - vol_target)**2
    loss += settings.SABR.lambda_smooth * smoothness_penalty(alpha,rho,nu)
    return loss

def calibrate_bucket(ccy, expiry, tenor, prev_params):
    beta = settings.SABR.beta_per_tenor.get(tenor, 0.0)
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    qmap = bucket_quotes(con, ccy, expiry, tenor)
    con.close()
    if "atm" not in qmap:
        logger.debug("No ATM quotes for %s %s %s", ccy, expiry, tenor)
        return None
    # For demo: assume ATM vol is first level (already normal vol)
    atm_vol = qmap["atm"][0]["level"]
    t_years = 0.5  # TODO: map expiry string to actual year fraction
    f = 0.02  # forward stub (replace with curve-based forward)
    # Derive theoretical strike positions for 25Δ using ATM vol
    k_payer = payer_25d_strike(f, atm_vol/100.0, t_years)
    k_receiver = receiver_25d_strike(f, atm_vol/100.0, t_years)

    # Wing target vols fall back to shifted ATM if no wing quotes
    payer_vol = (qmap.get("payer25") or [{"level": atm_vol + 0.6}])[0]["level"]
    receiver_vol = (qmap.get("receiver25") or [{"level": atm_vol - 0.6}])[0]["level"]

    # Weighting: ATM highest, wings lower if synthetic or missing
    targets = [
        (f, atm_vol/100.0, 1.0),
        (k_payer, payer_vol/100.0, 0.7 if "payer25" in qmap else 0.4),
        (k_receiver, receiver_vol/100.0, 0.7 if "receiver25" in qmap else 0.4)
    ]

    best=None
    random.seed(settings.RNG_SEED)
    starts=[]
    if prev_params:
        starts.append(prev_params)
    starts.append((atm_vol/100.0, 0.0, 0.5))
    while len(starts) < settings.SABR.max_multi_start:
        starts.append((
            (atm_vol/100.0)*random.uniform(0.9,1.1),
            random.uniform(-0.4,0.4),
            random.uniform(0.2,1.0)
        ))

    for (a0,rho0,nu0) in starts:
        a = max(settings.SABR.min_alpha,a0)
        rho = clamp(rho0,*settings.SABR.param_rho_bounds)
        nu = clamp(nu0,*settings.SABR.param_nu_bounds)

        if SCIPY_AVAILABLE:
            def obj(x):
                aa=max(settings.SABR.min_alpha,x[0])
                rr=clamp(x[1],*settings.SABR.param_rho_bounds)
                nn=clamp(x[2],*settings.SABR.param_nu_bounds)
                return sabr_target_loss(aa,rr,nn,beta,f,t_years,targets)
            res = minimize(obj, [a,rho,nu], method="L-BFGS-B",
                           bounds=[(settings.SABR.min_alpha, None),
                                   settings.SABR.param_rho_bounds,
                                   settings.SABR.param_nu_bounds],
                           options={"maxiter":200})
            if res.success:
                a,rho,nu = res.x
            else:
                # fallback manual refine
                a,rho,nu = manual_refine(a,rho,nu,beta,f,t_years,targets)
        else:
            a,rho,nu = manual_refine(a,rho,nu,beta,f,t_years,targets)

        fit_loss = sabr_target_loss(a,rho,nu,beta,f,t_years,targets)
        rmse = math.sqrt(fit_loss / sum(w for _,_,w in targets))
        arb = arbitrage_check((a,rho,nu),beta,f,t_years)
        jp = jump_penalty(prev_params,(a,rho,nu))
        composite = fit_loss + arb + jp
        cand=dict(alpha=a,rho=rho,nu=nu,rmse=rmse,arb=arb,jump=jp,composite=composite,beta=beta,
                  k_payer=k_payer,k_receiver=k_receiver)
        if best is None or composite < best["composite"]:
            best=cand

    logger.info("Calibrated %s %s %s SABR alpha=%.4f rho=%.3f nu=%.3f rmse=%.4f",
                ccy, expiry, tenor, best["alpha"], best["rho"], best["nu"], best["rmse"])
    return best

def persist_sabr_run(ccy, expiry, tenor, res, input_hash, prev_id):
    import sqlite3, datetime, json
    con = sqlite3.connect(settings.DB_PATH)
    now = datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
    params_json=json.dumps(dict(alpha=res["alpha"],rho=res["rho"],nu=res["nu"],beta=res["beta"]))
    with con:
        con.execute("""
            INSERT INTO smile_run (run_ts, ccy, expiry, tenor, model, model_version,
             params_json, rmse, noarb_score, jump_penalty, composite_score, champion,
             scoring_components_json, input_hash, prev_run_id)
             VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,(now,ccy,expiry,tenor,"sabr","sabr_v1.1",
             params_json,res["rmse"],res["arb"],res["jump"],res["composite"],1,
             json.dumps(dict(rmse=res["rmse"],arb=res["arb"],jump=res["jump"])),
             input_hash, prev_id))
        run_id = con.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
        # Publish nodes with modeled vols
        f = 0.02
        t_years=0.5
        nodes = [
            ("ATM","ATM", f),
            ("25P","25P", res["k_payer"]),
            ("25R","25R", res["k_receiver"])
        ]
        for node_type,node_key,k in nodes:
            model_vol = normal_sabr_implied(res["alpha"],res["beta"],res["rho"],res["nu"],f,k,t_years)
            con.execute("""
                INSERT INTO smile_nodes (run_id,ccy,expiry,tenor,node_type,node_key,strike,vol,confidence,created_ts)
                VALUES (?,?,?,?,?,?,?,?,?,?)
            """,(run_id,ccy,expiry,tenor,"delta",node_key,k,model_vol,"high",now))
    con.close()

def latest_champion_params(ccy, expiry, tenor):
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    cur = con.execute("""
      SELECT * FROM smile_run WHERE ccy=? AND expiry=? AND tenor=? AND champion=1
      ORDER BY run_ts DESC LIMIT 1
    """,(ccy,expiry,tenor))
    row=cur.fetchone()
    con.close()
    if not row: return None
    params=json.loads(row["params_json"])
    return (row["id"], (params["alpha"],params["rho"],params["nu"]))

def calibrate_surface():
    import hashlib
    for ccy in settings.CURRENCIES:
        for expiry in settings.EXPIRIES:
            for tenor in settings.TENORS:
                prev = latest_champion_params(ccy,expiry,tenor)
                prev_id = prev[0] if prev else None
                prev_params = prev[1] if prev else None
                res = calibrate_bucket(ccy,expiry,tenor, prev_params)
                if not res: 
                    logger.warning("Skipped calibration (missing data) %s %s %s", ccy, expiry, tenor)
                    continue
                input_hash=hashlib.sha1(f"{ccy}-{expiry}-{tenor}-{res['alpha']}-{res['rho']}-{res['nu']}".encode()).hexdigest()
                persist_sabr_run(ccy,expiry,tenor,res,input_hash,prev_id)