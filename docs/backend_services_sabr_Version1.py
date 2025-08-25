import json, math, random, time
from typing import List, Dict, Optional
import sqlite3
import numpy as np
from core.config_extended import settings
from core.util_math import clamp

# --- Simplified Normal SABR pricing helper (approximation only) ---
def normal_sabr_implied(alpha: float, beta: float, rho: float, nu: float, f: float, k: float, t: float) -> float:
    # Very simplified placeholder: ATM formula + skew & curvature approx
    # In production replace with full Hagan normal SABR formula.
    if t <= 0:
        return alpha
    if abs(f - k) < 1e-8:
        return alpha * (1 + 0.25 * (2 - 3 * rho**2) * (nu**2) * t)
    m = k - f
    base = alpha
    skew_term = rho * nu * m / max(alpha, 1e-6)
    curv_term = (nu**2) * m**2 / (24 * max(alpha, 1e-6)**2)
    return max(1e-6, base * (1 + 0.5 * skew_term + curv_term))

def bucket_quotes(con, ccy, expiry, tenor):
    cur = con.execute("""
        SELECT kind, level, ts, firm FROM quotes
        WHERE ccy=? AND expiry=? AND tenor=? 
        ORDER BY ts DESC LIMIT 50
    """,(ccy,expiry,tenor))
    rows = cur.fetchall()
    out = {}
    for r in rows:
        k = r["kind"]
        if k not in out:
            out[k] = []
        out[k].append(dict(level=r["level"], ts=r["ts"], firm=r["firm"]))
    return out

def compute_weights(q_list, latest_ts, conf):
    weights=[]
    for q in q_list:
        age = latest_ts - q["ts_epoch"]
        rec = 0.5 ** (age / conf.recency_half_life_sec)
        firm_w = 1.0 if q["firm"] else 0.6
        weights.append(rec * firm_w)
    s = sum(weights) or 1.0
    return [w/s for w in weights]

def arbitrage_check(params, beta, f, t, conf):
    # crude: sample strikes relative to f and ensure monotonic density approx (vol not absurd)
    alpha,rho,nu = params
    for m in range(conf.arb_grid_points):
        k = f + (m - conf.arb_grid_points//2) * 0.002
        v = normal_sabr_implied(alpha,beta,rho,nu,f,k,t)
        if not (0 < v < 5):  # simplistic sanity
            return 1.0
    return 0.0

def smoothness_penalty(alpha,rho,nu):
    return 0.01 * (rho**2 + nu**2)  # placeholder curvature regularizer

def jump_penalty(prev_params, params, lam):
    if not prev_params:
        return 0.0
    return lam * sum((params[i]-prev_params[i])**2 for i in range(3))

def calibrate_bucket(ccy, expiry, tenor, prev_params):
    beta = settings.SABR.beta_per_tenor.get(tenor, 0.0)
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    qmap = bucket_quotes(con, ccy, expiry, tenor)
    con.close()
    if not qmap.get("atm"):
        return None
    # Convert ts -> epoch seconds for weighting
    import datetime
    def parse_ts(ts):
        return datetime.datetime.fromisoformat(ts.replace("Z","")).timestamp()
    latest_ts = max(parse_ts(q["ts"]) for lst in qmap.values() for q in lst)
    for lst in qmap.values():
        for q in lst:
            q["ts_epoch"] = parse_ts(q["ts"])
    atm_samples = qmap["atm"]
    atm_level = atm_samples[0]["level"]
    f = atm_level/100.0 + 0.02  # synthetic forward proxy
    t = 0.5  # assume 6M average for demo

    # Wing quotes (payer25, receiver25) - choose first fresh
    payer = qmap.get("payer25",[{"level":atm_level+0.5,"ts_epoch":latest_ts,"firm":0}])[0]
    receiver = qmap.get("receiver25",[{"level":atm_level-0.5,"ts_epoch":latest_ts,"firm":0}])[0]

    targets = [
        ("atm", f, atm_level),
        ("payer25", f+0.002, payer["level"]),
        ("receiver25", f-0.002, receiver["level"])
    ]
    # Multi-start
    best = None
    random.seed(settings.RNG_SEED)
    starts = []
    if prev_params:
        starts.append(prev_params)
    starts.append((atm_level, 0.0, 0.5))
    while len(starts) < settings.SABR.max_multi_start:
        starts.append((atm_level * random.uniform(0.8,1.2),
                       random.uniform(-0.5,0.5),
                       random.uniform(0.2,1.0)))
    for (alpha0,rho0,nu0) in starts:
        alpha = max(settings.SABR.min_alpha, alpha0)
        rho = clamp(rho0, *settings.SABR.param_rho_bounds)
        nu = clamp(nu0, *settings.SABR.param_nu_bounds)

        # Simple local refinement (no external optimizer for brevity):
        lr = 0.1
        for _ in range(50):
            # Compute loss and coarse gradients numerically
            loss = 0.0
            for name,k,target_vol in targets:
                model_vol = normal_sabr_implied(alpha,beta,rho,nu,f,k,t)
                loss += (model_vol - target_vol)**2
            loss += settings.SABR.lambda_smooth * smoothness_penalty(alpha,rho,nu)
            # numeric partials
            def partial(var_index, delta):
                a,rh,nv = alpha,rho,nu
                if var_index==0: a = max(settings.SABR.min_alpha, alpha+delta)
                if var_index==1: rh = clamp(rho+delta,*settings.SABR.param_rho_bounds)
                if var_index==2: nv = clamp(nu+delta,*settings.SABR.param_nu_bounds)
                l=0
                for name,k,target_vol in targets:
                    mv=normal_sabr_implied(a,beta,rh,nv,f,k,t)
                    l+=(mv-target_vol)**2
                l += settings.SABR.lambda_smooth * smoothness_penalty(a,rh,nv)
                return l
            d_alpha = (partial(0,1e-4)-loss)/1e-4
            d_rho   = (partial(1,1e-4)-loss)/1e-4
            d_nu    = (partial(2,1e-4)-loss)/1e-4
            alpha -= lr * d_alpha
            rho   -= lr * d_rho
            nu    -= lr * d_nu
            alpha = max(settings.SABR.min_alpha, alpha)
            rho = clamp(rho,*settings.SABR.param_rho_bounds)
            nu  = clamp(nu,*settings.SABR.param_nu_bounds)
        final_loss=0
        for name,k,target_vol in targets:
            final_loss += (normal_sabr_implied(alpha,beta,rho,nu,f,k,t)-target_vol)**2
        arb_score = arbitrage_check((alpha,rho,nu), beta, f, t, settings.SABR)
        jp = jump_penalty(prev_params, (alpha,rho,nu), settings.SABR.lambda_jump)
        composite = final_loss + arb_score + jp
        if best is None or composite < best["composite"]:
            best = dict(alpha=alpha,rho=rho,nu=nu,rmse=math.sqrt(final_loss/len(targets)),
                        arb=arb_score,jump=jp,composite=composite,beta=beta)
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
        """,(now,ccy,expiry,tenor,"sabr","sabr_v1.0",
             params_json,res["rmse"],res["arb"],res["jump"],res["composite"],1,
             json.dumps(dict(rmse=res["rmse"],arb=res["arb"],jump=res["jump"])),
             input_hash, prev_id))
        run_id = con.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
        # Publish nodes (ATM / payer25 / receiver25)
        for node_key,vol in [("ATM",0),("25P",+0.002),("25R",-0.002)]:
            # For demo node vol = modeled vol at offset
            k = 0.02 + (0 if node_key=="ATM" else (0.002 if node_key=="25P" else -0.002))
            model_vol = normal_sabr_implied(res["alpha"],res["beta"],res["rho"],res["nu"],0.02,k,0.5)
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
    import hashlib, datetime
    for ccy in settings.CURRENCIES:
        for expiry in settings.EXPIRIES:
            for tenor in settings.TENORS:
                prev = latest_champion_params(ccy,expiry,tenor)
                prev_id = prev[0] if prev else None
                prev_params = prev[1] if prev else None
                res = calibrate_bucket(ccy,expiry,tenor, prev_params)
                if not res:
                    continue
                input_hash=hashlib.sha1(f"{ccy}-{expiry}-{tenor}-{res['alpha']}-{res['rho']}-{res['nu']}".encode()).hexdigest()
                persist_sabr_run(ccy,expiry,tenor,res,input_hash,prev_id)