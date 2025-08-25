import sqlite3, datetime, json, math
from core.config_extended import settings
from core.util_maturity import parse_expiry_to_years
from services.curve import forward_rate
from services.sabr import normal_sabr_implied
from services.ssvi import ssvi_normal_vol

DELTA_GRID = [0.10,0.25,0.50,0.75,0.90]  # receiver payer mapping normal

def _latest_champion(ccy, expiry, tenor):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    row=con.execute("""
      SELECT id, model, params_json, run_ts FROM smile_run
      WHERE ccy=? AND expiry=? AND tenor=? AND champion=1
      ORDER BY run_ts DESC LIMIT 1
    """,(ccy,expiry,tenor)).fetchone()
    con.close()
    if not row: return None
    return row

def _insert_nodes(run_id, ccy, expiry, tenor, nodes):
    con=sqlite3.connect(settings.DB_PATH)
    now=datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
    with con:
        for n in nodes:
            con.execute("""
              INSERT INTO smile_nodes (run_id, ccy, expiry, tenor, node_type, node_key, strike, vol, confidence, created_ts, source_model, is_interpolated)
              VALUES (?,?,?,?,?,?,?,?,?,?,?,1)
            """,(run_id, ccy, expiry, tenor,"delta", n["key"], n["strike"], n["vol"], n.get("confidence","high"), now, n["model"]))
    con.close()

def _delta_to_strike_normal(f, sigma, t, delta_call):
    # k = f - sigma sqrt(t) Phi^{-1}(delta_call)
    import math
    from core.util_option_math import _Phi_inv
    return f - sigma*math.sqrt(t)*_Phi_inv(delta_call)

def generate_interpolated_nodes(ccy, expiry, tenor):
    champ=_latest_champion(ccy,expiry,tenor)
    if not champ: return
    model = champ["model"]
    params=json.loads(champ["params_json"])
    t=parse_expiry_to_years(expiry)
    if t<=0: t=0.5
    fwd=forward_rate(ccy,expiry,tenor)
    nodes=[]
    if model=="sabr":
        alpha=params["alpha"]; rho=params["rho"]; nu=params["nu"]; beta=params["beta"]
        for d in DELTA_GRID:
            # call deltas: d <=0.5 => receiver side (put); we'll treat symmetrical
            strike=_delta_to_strike_normal(fwd, alpha, t, d)
            vol=normal_sabr_implied(alpha,beta,rho,nu,fwd,strike,t)
            nodes.append(dict(key=f"{int(d*100)}D", strike=strike, vol=vol, model="sabr"))
    else:  # ssvi
        a,b,rho,m,sigma=params["a"],params["b"],params["rho"],params["m"],params["sigma"]
        # approximate ATM vol (k=0)
        for d in DELTA_GRID:
            strike=_delta_to_strike_normal(fwd, 0.01+a, t, d)  # crude initial sigma for strike mapping
            k_m = strike - fwd
            vol=ssvi_normal_vol((a,b,rho,m,sigma),k_m,t)
            nodes.append(dict(key=f"{int(d*100)}D", strike=strike, vol=vol, model="ssvi"))
    _insert_nodes(champ["id"], ccy, expiry, tenor, nodes)