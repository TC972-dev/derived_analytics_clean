import json, random, math, sqlite3, datetime
import numpy as np
from core.config_extended import settings
from core.util_rolling import rolling_stats_generic

random.seed(settings.RNG_SEED)

def mock_cms_series(ccy, cms_tenor, expiry, n=40):
    # deterministic-ish surrogate using seed + small trend + noise
    base=0.02 + (hash(ccy+cms_tenor+expiry)%100)/10000
    arr=[base]
    for i in range(1,n):
        arr.append(arr[-1] + random.uniform(-0.0003,0.0003))
    return arr

def mock_swaption_factor_series(ccy, expiry, tenor_list, n):
    factors={}
    for ten in tenor_list:
        base=0.18 + (hash(ccy+expiry+ten)%100)/10000
        seq=[base]
        for i in range(1,n):
            seq.append(seq[-1]+random.uniform(-0.001,0.001))
        factors[ten]=seq
    return factors

def regression(X,y):
    # OLS with ridge floor
    Xt = X.T
    lam=1e-6
    beta = np.linalg.inv(Xt@X + lam*np.eye(X.shape[1])) @ Xt @ y
    yhat = X @ beta
    resid = y - yhat
    ss_res = (resid**2).sum()
    ss_tot = ((y - y.mean())**2).sum()
    r2 = 1 - ss_res/ss_tot if ss_tot>0 else 0
    return beta, resid, r2

def run_cms_proxy():
    ccy="EUR"  # phase 1 single structure
    cms_tenor="10y-2y"
    expiry="3M"
    window=settings.CMS.window_days
    n = min(40, window+5)
    cms_series = mock_cms_series(ccy,cms_tenor,expiry,n)
    factor_tenors = settings.TENORS[:settings.CMS.max_factors]
    factors = mock_swaption_factor_series(ccy,expiry,factor_tenors,n)
    # Build matrix (rows = observations)
    X = np.vstack([factors[t] for t in factor_tenors]).T
    y = np.array(cms_series)
    beta,resid,r2 = regression(X,y)
    residual_today = float(resid[-1])
    mean,std = rolling_stats_generic("cms_regression","residual",
        "ccy=? AND cms_tenor=? AND expiry=?",(ccy,cms_tenor,expiry), window)
    residual_z=None
    if std>1e-6: residual_z = max(-3,min(3,(residual_today-mean)/std))
    status="ok"
    if r2 < settings.CMS.r2_min:
        status="unstable"
    now = datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
    con = sqlite3.connect(settings.DB_PATH)
    with con:
        con.execute("""
          INSERT INTO cms_regression (ts,ccy,cms_tenor,expiry,dependent_vol,betas_json,residual,residual_z,r2,window_days,status)
          VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """,(now,ccy,cms_tenor,expiry,float(y[-1]),json.dumps(dict(tenors=factor_tenors,betas=beta.tolist())),
             residual_today,residual_z,r2,window,status))
    con.close()

def latest_cms(ccy="EUR", cms_tenor="10y-2y", expiry="3M", limit=50):
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    cur=con.execute("""
      SELECT * FROM cms_regression WHERE ccy=? AND cms_tenor=? AND expiry=?
      ORDER BY ts DESC LIMIT ?
    """,(ccy,cms_tenor,expiry,limit))
    rows=[dict(r) for r in cur.fetchall()]
    con.close()
    return rows