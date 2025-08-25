import sqlite3, datetime, json, math
from core.config_extended import settings
from core.util_maturity import parse_expiry_to_years

def _fetch_champion_atm(ccy, expiry, tenor):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    row=con.execute("""
      SELECT model, params_json, run_ts FROM smile_run
      WHERE ccy=? AND expiry=? AND tenor=? AND champion=1
      ORDER BY run_ts DESC LIMIT 1
    """,(ccy,expiry,tenor)).fetchone()
    con.close()
    if not row: return None
    params=json.loads(row["params_json"])
    # ATM vol approximations: for SSVI 'a' component influences; we store ATM node separately?
    # For simplicity: fetch matching smile_nodes ATM for run
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    atm_node=con.execute("""
      SELECT vol FROM smile_nodes WHERE ccy=? AND expiry=? AND tenor=? AND node_key='ATM'
      ORDER BY created_ts DESC LIMIT 1
    """,(ccy,expiry,tenor)).fetchone()
    con.close()
    if not atm_node: return None
    return float(atm_node["vol"])

def scan_calendar_monotonic(ccy, tenor):
    # Build list of (T, total variance) sorted by maturity
    pairs=[]
    for expiry in settings.EXPIRIES:
        try:
            T=parse_expiry_to_years(expiry)
        except:
            continue
        atm_vol=_fetch_champion_atm(ccy,expiry,tenor)
        if atm_vol is None: continue
        w = (atm_vol**2) * max(T,1e-6)
        pairs.append((expiry,T,w))
    pairs.sort(key=lambda x: x[1])
    violations=[]
    for i in range(len(pairs)-1):
        e_short,T_short,w_short=pairs[i]
        e_long,T_long,w_long=pairs[i+1]
        if w_short - w_long > 1e-6:  # violation
            diff_bp=(w_short - w_long)*10000
            severity = "info" if diff_bp<1 else "warn" if diff_bp<3 else "major"
            violations.append((e_short,e_long,w_short,w_long,diff_bp,severity))
    if violations:
        con=sqlite3.connect(settings.DB_PATH)
        now=datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
        with con:
            for v in violations:
                e_s,e_l,w_s,w_l,dbp,sev=v
                con.execute("""
                  INSERT INTO calendar_arb_flags (scan_ts,ccy,tenor,model,node_key,maturity_short,maturity_long,w_short,w_long,violation_bp,severity,details_json)
                  VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
                """,(now,ccy,tenor,"champion","ATM",e_s,e_l,w_s,w_l,dbp,sev,json.dumps({})))
        con.close()
    return violations

def calendar_penalty_for_bucket(ccy, tenor):
    """
    Return a scalar penalty for a bucket used in composite score weighting.
    If any violation involving this tenor across adjacent expiries exists in last scan, add penalty.
    """
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    row=con.execute("""
      SELECT count(*) AS cnt FROM calendar_arb_flags
      WHERE ccy=? AND tenor=? AND scan_ts >= datetime('now','-10 minutes')
    """,(ccy,tenor)).fetchone()
    con.close()
    cnt=row["cnt"] if row else 0
    if cnt==0: return 0.0
    return min(0.05*cnt, 0.25)  # cap penalty