import sqlite3, json, math, hashlib, datetime
from core.config_extended import settings

def _latest_models(ccy, expiry, tenor):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    rows=con.execute("""
      SELECT * FROM smile_run
      WHERE ccy=? AND expiry=? AND tenor=? 
        AND run_ts >= datetime('now','-30 minutes')
      ORDER BY run_ts DESC
    """,(ccy,expiry,tenor)).fetchall()
    con.close()
    # keep last SABR & SSVI
    sabr=None; ssvi=None
    for r in rows:
        if r["model"]=="sabr" and not sabr:
            sabr=r
        elif r["model"]=="ssvi" and not ssvi:
            ssvi=r
        if sabr and ssvi: break
    return sabr, ssvi

def _extract_metrics(run_id):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    rows=con.execute("""
      SELECT node_key, vol FROM smile_nodes WHERE run_id=? AND node_key IN ('25P','ATM','25R')
    """,(run_id,)).fetchall()
    con.close()
    vols={r["node_key"]: r["vol"] for r in rows}
    if "ATM" not in vols: return None
    atm=vols["ATM"]
    payer=vols.get("25P", atm)
    receiver=vols.get("25R", atm)
    skew=payer - receiver
    curvature=0.5*(payer+receiver) - atm
    return dict(atm=atm, skew=skew, curvature=curvature)

def _weights(sabr_run, ssvi_run):
    # If only one model exists fallback weight=1
    if sabr_run and not ssvi_run: return {"sabr":1.0,"ssvi":0.0}
    if ssvi_run and not sabr_run: return {"sabr":0.0,"ssvi":1.0}
    if not sabr_run and not ssvi_run: return {}
    m=settings.ENSEMBLE.method
    sabr_rmse=sabr_run["rmse"]; ssvi_rmse=ssvi_run["rmse"]
    if m=="inverse_rmse":
        w_sabr=1/(sabr_rmse+1e-6); w_ssvi=1/(ssvi_rmse+1e-6)
    else:  # softmax
        t=settings.ENSEMBLE.softmax_temp
        import math
        w_sabr=math.exp(-sabr_rmse/t); w_ssvi=math.exp(-ssvi_rmse/t)
    s=w_sabr+w_ssvi
    w_sabr/=s; w_ssvi/=s
    # apply caps
    dom_cap=settings.ENSEMBLE.dominance_cap
    min_w=settings.ENSEMBLE.min_weight
    # enforce min weight and dominance cap if both valid
    w_sabr=max(w_sabr,min_w); w_ssvi=max(w_ssvi,min_w)
    s=w_sabr+w_ssvi
    w_sabr/=s; w_ssvi/=s
    if w_sabr>dom_cap:
        w_sabr=dom_cap; w_ssvi=1-dom_cap
    if w_ssvi>dom_cap:
        w_ssvi=dom_cap; w_sabr=1-dom_cap
    return {"sabr":w_sabr,"ssvi":w_ssvi}

def blend_bucket(ccy, expiry, tenor):
    sabr,ssvi=_latest_models(ccy,expiry,tenor)
    if not (sabr or ssvi):
        return
    sabr_metrics=_extract_metrics(sabr["id"]) if sabr else None
    ssvi_metrics=_extract_metrics(ssvi["id"]) if ssvi else None
    if not (sabr_metrics or ssvi_metrics):
        return
    weights=_weights(sabr,ssvi)
    atm=0.0; skew=0.0; curvature=0.0
    dispersion={}
    comps=[]
    for name, w in weights.items():
        if w==0: continue
        m = sabr_metrics if name=="sabr" else ssvi_metrics
        if not m: continue
        atm+=w*m["atm"]; skew+=w*m["skew"]; curvature+=w*m["curvature"]
        comps.append((w,m))
    # dispersion (weighted variance)
    def disp(key):
        return math.sqrt(sum(w*(m[key]- (atm if key=='atm' else skew if key=='skew' else curvature))**2 for w,m in comps))
    dispersion=dict(atm=disp('atm'), skew=disp('skew'), curvature=disp('curvature'))
    # Confidence heuristic: downgrade if any dispersion / atm > threshold
    threshold=settings.ENSEMBLE.disagreement_z_cap
    rel_disp = max(dispersion['atm']/max(atm,1e-6), dispersion['skew']/max(abs(skew)+1e-6,1e-6))
    confidence="high"
    rationale=[]
    if rel_disp>threshold:
        confidence="medium"; rationale.append("model_dispersion")
    con=sqlite3.connect(settings.DB_PATH)
    now=datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
    prov_hash=hashlib.sha1(f"{ccy}-{expiry}-{tenor}-{atm:.6f}-{skew:.6f}-{curvature:.6f}".encode()).hexdigest()
    with con:
        con.execute("""
          INSERT INTO smile_ensemble (run_ts,ccy,expiry,tenor,blended_atm,blended_skew,blended_curvature,weights_json,dispersion_json,confidence,rationale_json,provenance_hash)
          VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """,(now,ccy,expiry,tenor,atm,skew,curvature,json.dumps(weights),json.dumps(dispersion),confidence,json.dumps(rationale),prov_hash))
    con.close()