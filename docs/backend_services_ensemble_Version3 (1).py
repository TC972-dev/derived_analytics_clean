"""
Refactored ensemble module extended to:
1. Publish blended delta nodes into smile_ensemble_nodes.
2. Compute node-level model divergence and raise MODEL_DIVERGENCE alerts.
3. Provide per-node dispersion for diagnostics.

Existing logic (blending at node level) preserved.
"""
from __future__ import annotations
import sqlite3, json, math, hashlib, datetime
from typing import Dict, List, Tuple
from core.config_extended import settings

PAYER25_PREFERENCE = ["25D", "25P"]
RECEIVER25_PREFERENCE = ["75D", "25R"]
ATM_PREFERENCE = ["50D", "ATM"]

DELTA_KEY_ORDER = {
    "10D": 0.10, "25D": 0.25, "50D": 0.50, "75D": 0.75, "90D": 0.90,
    "25P": 0.25, "25R": 0.75, "ATM": 0.50
}

PUBLISH_KEYS = ["10D","25D","50D","75D","90D"]

def _latest_models(ccy, expiry, tenor):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    rows=con.execute("""
      SELECT * FROM smile_run
      WHERE ccy=? AND expiry=? AND tenor=?
        AND run_ts >= datetime('now','-45 minutes')
      ORDER BY run_ts DESC
    """,(ccy,expiry,tenor)).fetchall()
    con.close()
    sabr=None; ssvi=None
    for r in rows:
        if r["model"]=="sabr" and not sabr:
            sabr=r
        elif r["model"]=="ssvi" and not ssvi:
            ssvi=r
        if sabr and ssvi:
            break
    return sabr, ssvi

def _fetch_node_vols(run_id: int) -> Dict[str,float]:
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    rows=con.execute("""
      SELECT node_key, vol FROM smile_nodes
      WHERE run_id=? AND node_type='delta'
    """,(run_id,)).fetchall()
    con.close()
    return {r["node_key"]: r["vol"] for r in rows}

def _linear_interp_delta(target: float, delta_map: Dict[float,float]) -> float | None:
    if not delta_map:
        return None
    ds = sorted(delta_map.keys())
    if target <= ds[0]:
        return delta_map[ds[0]]
    if target >= ds[-1]:
        return delta_map[ds[-1]]
    for i in range(1,len(ds)):
        d0, d1 = ds[i-1], ds[i]
        if d0 <= target <= d1:
            v0, v1 = delta_map[d0], delta_map[d1]
            w = (target - d0)/(d1 - d0) if d1 != d0 else 0.0
            return v0 + (v1 - v0)*w
    return None

def _select_required_nodes(node_vols: Dict[str,float]):
    rationale={}
    delta_map = {DELTA_KEY_ORDER[k]:v for k,v in node_vols.items() if k in DELTA_KEY_ORDER}
    def pick(preferences: List[str], target_delta: float, tag: str):
        for k in preferences:
            if k in node_vols:
                rationale[f"{tag}_sel"]=f"direct:{k}"
                return node_vols[k]
        val = _linear_interp_delta(target_delta, delta_map)
        if val is not None:
            rationale[f"{tag}_sel"]="interp"
            return val
        if "ATM" in node_vols:
            rationale[f"{tag}_sel"]="fallback_ATM"
            return node_vols["ATM"]
        rationale[f"{tag}_sel"]="missing"
        return 0.0
    vol50 = pick(ATM_PREFERENCE, 0.50, "atm")
    vol25 = pick(PAYER25_PREFERENCE, 0.25, "25d")
    vol75 = pick(RECEIVER25_PREFERENCE, 0.75, "75d")
    return vol25, vol75, vol50, rationale, delta_map

def _weights(sabr_run, ssvi_run):
    if sabr_run and not ssvi_run: return {"sabr":1.0,"ssvi":0.0}
    if ssvi_run and not sabr_run: return {"sabr":0.0,"ssvi":1.0}
    if not sabr_run and not ssvi_run: return {}
    method = settings.ENSEMBLE.method
    sabr_rmse = sabr_run["rmse"]; ssvi_rmse = ssvi_run["rmse"]
    if method == "inverse_rmse":
        w_sabr = 1/(sabr_rmse + 1e-6); w_ssvi = 1/(ssvi_rmse + 1e-6)
    else:
        t = settings.ENSEMBLE.softmax_temp
        w_sabr = math.exp(-sabr_rmse/t); w_ssvi = math.exp(-ssvi_rmse/t)
    s = w_sabr + w_ssvi
    w_sabr /= s; w_ssvi /= s
    min_w = settings.ENSEMBLE.min_weight
    dom_cap = settings.ENSEMBLE.dominance_cap
    w_sabr = max(w_sabr, min_w)
    w_ssvi = max(w_ssvi, min_w)
    s = w_sabr + w_ssvi
    w_sabr/=s; w_ssvi/=s
    if w_sabr > dom_cap:
        w_sabr = dom_cap; w_ssvi = 1-dom_cap
    if w_ssvi > dom_cap:
        w_ssvi = dom_cap; w_sabr = 1-dom_cap
    return {"sabr":w_sabr,"ssvi":w_ssvi}

def _derived_metrics(vol25, vol75, vol50):
    skew = vol25 - vol75
    curvature = 0.5*(vol25 + vol75) - vol50
    return skew, curvature

def _publish_ensemble_nodes(ccy, expiry, tenor, blended_nodes, weights, constituent_nodes):
    if not settings.PUBLISH_ENSEMBLE_NODES:
        return
    now = datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
    con=sqlite3.connect(settings.DB_PATH)
    with con:
        for nk, delta_val, vol, disp, constituents in blended_nodes:
            con.execute("""
              INSERT INTO smile_ensemble_nodes
                 (run_ts, ccy, expiry, tenor, delta, node_key, vol, weights_json, dispersion, constituents_json, provenance_hash, created_ts)
              VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """,(now, ccy, expiry, tenor, delta_val, nk, vol,
                 json.dumps(weights),
                 disp,
                 json.dumps([{"model":m,"vol":constituent_nodes[m].get(nk)} for m in constituent_nodes]),
                 hashlib.sha1(f"{ccy}-{expiry}-{tenor}-{nk}-{vol:.6f}".encode()).hexdigest(),
                 now))
    con.close()

def _raise_divergence_alerts(ccy, expiry, tenor, divergences, blended_atm):
    if not divergences: return
    con=sqlite3.connect(settings.DB_PATH)
    now = datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
    with con:
        for d in divergences:
            con.execute("""
              INSERT INTO smile_alerts (ts, ccy, expiry, tenor, alert_type, severity, details_json)
              VALUES (?,?,?,?,?,?,?)
            """,(now, ccy, expiry, tenor, "MODEL_DIVERGENCE", d["severity"], json.dumps(d)))
    con.close()

def blend_bucket(ccy, expiry, tenor):
    sabr_run, ssvi_run = _latest_models(ccy, expiry, tenor)
    if not (sabr_run or ssvi_run):
        return

    sabr_nodes = _fetch_node_vols(sabr_run["id"]) if sabr_run else {}
    ssvi_nodes = _fetch_node_vols(ssvi_run["id"]) if ssvi_run else {}
    if not (sabr_nodes or ssvi_nodes):
        return

    weights = _weights(sabr_run, ssvi_run)

    model_components=[]
    constituent_delta_maps={}
    for model_name, run_row, node_map in (("sabr",sabr_run,sabr_nodes),("ssvi",ssvi_run,ssvi_nodes)):
        if run_row and weights.get(model_name,0)>0:
            vol25, vol75, vol50, rationale, delta_map = _select_required_nodes(node_map)
            skew, curvature = _derived_metrics(vol25, vol75, vol50)
            model_components.append(dict(
                model=model_name, weight=weights[model_name],
                vol25=vol25, vol75=vol75, vol50=vol50,
                atm=vol50, skew=skew, curvature=curvature,
                delta_map=delta_map, rationale=rationale
            ))
            constituent_delta_maps[model_name] = delta_map

    if not model_components:
        return

    # Blend at required deltas (publish grid PUBLISH_KEYS)
    blended_node_vals={}
    node_constituents={}  # model -> {node_key: vol}
    for m in model_components:
        node_constituents[m["model"]]={}

    def get_delta_vol(component, target_delta):
        # If exact exists use; else linear interp
        dm = component["delta_map"]
        if target_delta in dm:
            return dm[target_delta]
        return _linear_interp_delta(target_delta, dm) or component["atm"]

    delta_list = settings.ENSEMBLE_NODE_DELTAS
    for d in delta_list:
        # store per model
        for comp in model_components:
            node_constituents[comp["model"]][f"{int(d*100)}D"] = get_delta_vol(comp, d)
        blended_node_vals[d] = sum(comp["weight"] * get_delta_vol(comp, d) for comp in model_components)

    # Compute base skew/curvature from blended nodes (25D/75D/50D)
    blend_vol25 = blended_node_vals.get(0.25)
    blend_vol75 = blended_node_vals.get(0.75)
    blend_vol50 = blended_node_vals.get(0.50)
    blended_skew, blended_curv = _derived_metrics(blend_vol25, blend_vol75, blend_vol50)
    blended_atm = blend_vol50

    # Dispersion per delta
    delta_dispersion={}
    for d in delta_list:
        mean = blended_node_vals[d]
        var = sum(comp["weight"]*(get_delta_vol(comp,d)-mean)**2 for comp in model_components)
        delta_dispersion[d]=math.sqrt(max(0,var))

    # Metric dispersion (for record)
    def wvar_metric(key):
        mean = blended_atm if key=="atm" else (blended_skew if key=="skew" else blended_curv)
        return sum(comp["weight"]*(comp[key]-mean)**2 for comp in model_components)
    dispersion = {
        "atm": math.sqrt(max(0,wvar_metric("atm"))),
        "skew": math.sqrt(max(0,wvar_metric("skew"))),
        "curvature": math.sqrt(max(0,wvar_metric("curvature")))
    }

    # Confidence
    rel_disp_atm = dispersion["atm"]/max(blended_atm,1e-6)
    confidence="high"
    rationale_list=[]
    if rel_disp_atm > settings.ENSEMBLE.disagreement_z_cap:
        confidence="medium"; rationale_list.append("model_dispersion")
    if len(model_components)==1:
        rationale_list.append("single_model")

    prov_hash=hashlib.sha1(f"{ccy}-{expiry}-{tenor}-{blended_atm:.6f}-{blended_skew:.6f}-{blended_curv:.6f}".encode()).hexdigest()
    now=datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"

    con=sqlite3.connect(settings.DB_PATH)
    with con:
        con.execute("""
          INSERT INTO smile_ensemble (run_ts,ccy,expiry,tenor,
             blended_atm,blended_skew,blended_curvature,
             weights_json,dispersion_json,confidence,rationale_json,provenance_hash)
          VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """,(now,ccy,expiry,tenor,
             blended_atm, blended_skew, blended_curv,
             json.dumps({c["model"]:c["weight"] for c in model_components}),
             json.dumps(dispersion),
             confidence,
             json.dumps(dict(model_notes=[c["rationale"] for c in model_components],
                             ensemble=rationale_list)),
             prov_hash))
    con.close()

    # Publish extended nodes
    blended_nodes_payload=[]
    for d in delta_list:
        key=f"{int(d*100)}D"
        blended_vol=blended_node_vals[d]
        disp=delta_dispersion[d]
        blended_nodes_payload.append((key, d, blended_vol, disp, node_constituents))
    _publish_ensemble_nodes(ccy, expiry, tenor, blended_nodes_payload, {c["model"]:c["weight"] for c in model_components}, node_constituents)

    # Divergence alerts
    divergences=[]
    # Focus on ATM & wings: 25D / 75D
    for tag, target_delta, thresh in [
        ("ATM",0.50, settings.ENSEMBLE_DIVERGENCE_THRESH_ATM),
        ("25D",0.25, settings.ENSEMBLE_DIVERGENCE_THRESH_WING),
        ("75D",0.75, settings.ENSEMBLE_DIVERGENCE_THRESH_WING)
    ]:
        vols=[ get_delta_vol(comp,target_delta) for comp in model_components ]
        if len(vols)<2: continue
        max_diff=max(vols)-min(vols)
        if max_diff > thresh:
            severity = "warn" if max_diff < settings.ENSEMBLE_DIVERGENCE_ALERT_SEVERITY2 else "major"
            divergences.append(dict(
                point=tag,
                delta=target_delta,
                diff=max_diff,
                threshold=thresh,
                severity=severity,
                models=[{"model":comp["model"],"vol":get_delta_vol(comp,target_delta)} for comp in model_components]
            ))
    _raise_divergence_alerts(ccy, expiry, tenor, divergences, blended_atm)