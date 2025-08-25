import json, random, math, sqlite3, datetime
from core.config_extended import settings
from core.util_math import black_to_normal_approx
from core.util_rolling import rolling_stats_generic

random.seed(settings.RNG_SEED)

def mock_capfloor_black_vol(swaption_vol):
    # synthetic: cap/floor ~ swaption vol +/- small diff
    return max(0.0001, (swaption_vol/100.0 + random.uniform(-0.002,0.002)))

def mock_futures_replication(swaption_vol):
    # replication vol slightly lower with coverage factor
    coverage = random.uniform(0.7,0.9)
    replicated = (swaption_vol/100.0)*coverage
    return coverage, replicated

def compute_basis_snapshot():
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    now = datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
    # Simplify: use last metric_history ATM as swaption vol
    cur=con.execute("""
        SELECT ccy,expiry,tenor,level FROM metric_history
        WHERE metric='atm' AND ts IN (
            SELECT max(ts) FROM metric_history WHERE metric='atm' GROUP BY ccy,expiry,tenor
        )
    """)
    rows=cur.fetchall()
    for r in rows:
        ccy,expiry,tenor,atm=r["ccy"],r["expiry"],r["tenor"],r["level"]
        # CAP/FLOOR basis
        cap_black = mock_capfloor_black_vol(atm)
        cap_normal = black_to_normal_approx(f=0.02,k=0.02,sigma_black=cap_black,t=0.5)
        basis_cf = (atm/100.0 - cap_normal)*10000  # convert to bp for demonstration
        # futures replication
        coverage, rep = mock_futures_replication(atm)
        basis_fut = (atm/100.0 - rep)*10000
        for btype, basis_val, rep_vol, inputs in [
            ("swaption_capfloor", basis_cf, cap_normal, dict(cap_black=cap_black,cap_norm=cap_normal)),
            ("swaption_futures", basis_fut, rep, dict(coverage=coverage, replicated=rep))
        ]:
            mean,std = rolling_stats_generic("basis_snapshot","basis_bp",
                "ccy=? AND expiry=? AND tenor=? AND basis_type=?",(ccy,expiry,tenor,btype), settings.BASIS.rolling_days)
            z=None
            if std>0.5:
                z = max(-3,min(3,(basis_val-mean)/std))
            quality="ok"
            if btype=="swaption_futures":
                if coverage < settings.BASIS.coverage_invalid: quality="invalid"
                elif coverage < settings.BASIS.coverage_warn: quality="sparse"
            with con:
                con.execute("""
                    INSERT INTO basis_snapshot (ts,ccy,expiry,tenor,basis_type,swaption_vol,replicated_vol,basis_bp,zscore,inputs_json,quality_flag)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?)
                """,(now,ccy,expiry,tenor,btype,atm/100.0,rep_vol,basis_val,z,json.dumps(inputs),quality))
    con.close()

def latest_basis(ccy, btype):
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    cur=con.execute("""
      SELECT * FROM basis_snapshot WHERE ccy=? AND basis_type=? 
      ORDER BY ts DESC LIMIT 100
    """,(ccy,btype))
    rows=[dict(r) for r in cur.fetchall()]
    con.close()
    return rows