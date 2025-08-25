"""
Ensemble blending refactored to derive skew & curvature directly
from blended delta node vols instead of blending precomputed
model-level skew/curvature. This ensures internal consistency
when the node grid expands (e.g. 10D/25D/50D/75D/90D).

Definitions (normal vols, call delta convention):
- ATM: 50D (fallback: 'ATM')
- 25Δ payer (OTM payer): 25D (fallback: '25P')
- 25Δ receiver (OTM receiver): 75D (fallback: '25R')
Skew (25RR) = vol_25D - vol_75D
Curvature (25BF) = 0.5*(vol_25D + vol_75D) - vol_50D

Dispersion is computed on the same derived metrics from
constituent model node vols.

Assumptions:
- Interpolation job has inserted extended nodes with keys like
  '10D','25D','50D','75D','90D' OR legacy keys 'ATM','25P','25R'.
- If a required delta node missing for a model, linear delta-space
  interpolation is attempted between nearest neighbor deltas.
- If interpolation still not possible, fall back to using the
  available counterpart (e.g., use ATM for missing 25D) and note
  rationale.

Environment-driven weighting method & caps retained.
"""
from __future__ import annotations
import sqlite3, json, math, hashlib, datetime
from typing import Dict, List, Tuple
from core.config_extended import settings

# ---- Helpers to retrieve node vols per model run ----

PAYER25_PREFERENCE = ["25D", "25P"]
RECEIVER25_PREFERENCE = ["75D", "25R"]
ATM_PREFERENCE = ["50D", "ATM"]

DELTA_KEY_ORDER = {
    "10D": 0.10, "25D": 0.25, "50D": 0.50, "75D": 0.75, "90D": 0.90,
    "25P": 0.25, "25R": 0.75, "ATM": 0.50
}

def _latest_models(ccy, expiry, tenor):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    # Limit lookback window; adjust if calibration less frequent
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

def _linear_interp_delta(target: float, delta_map: Dict[str,float]) -> float | None:
    # delta_map: delta_value -> vol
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

def _select_required_nodes(node_vols: Dict[str,float]) -> Tuple[float,float,float,Dict[str,str]]:
    """
    Returns (vol_25D, vol_75D, vol_50D, rationale_map)
    rationale_map holds chosen keys & interpolation notes.
    """
    rationale={}
    # Build delta->vol map
    delta_map={}
    for k,v in node_vols.items():
        if k in DELTA_KEY_ORDER:
            delta_map[DELTA_KEY_ORDER[k]] = v

    # Helper to pick key or interpolate
    def pick(preferences: List[str], target_delta: float) -> Tuple[float,str]:
        for key in preferences:
            if key in node_vols:
                rationale[f"pick_{target_delta}"] = f"direct:{key}"
                return node_vols[key], key
        # Interpolate
        val = _linear_interp_delta(target_delta, delta_map)
        if val is not None:
            rationale[f"pick_{target_delta}"] = "interpolated"
            return val, "interp"
        # Fallback: use ATM if exists
        if "ATM" in node_vols:
            rationale[f"pick_{target_delta}"] = "fallback_ATM"
            return node_vols["ATM"], "ATM_fallback"
        return 0.0, "missing"

    vol50, key_atm = pick(ATM_PREFERENCE, 0.50)
    vol25, key_25 = pick(PAYER25_PREFERENCE, 0.25)
    vol75, key_75 = pick(RECEIVER25_PREFERENCE, 0.75)

    rationale["atm_key_used"]=key_atm
    rationale["25d_key_used"]=key_25
    rationale["75d_key_used"]=key_75

    return vol25, vol75, vol50, rationale

# ---- Weighting & Dispersion ----

def _weights(sabr_run, ssvi_run):
    if sabr_run and not ssvi_run: return {"sabr":1.0,"ssvi":0.0}
    if ssvi_run and not sabr_run: return {"sabr":0.0,"ssvi":1.0}
    if not sabr_run and not ssvi_run: return {}
    method = settings.ENSEMBLE.method
    sabr_rmse = sabr_run["rmse"]; ssvi_rmse = ssvi_run["rmse"]
    if method == "inverse_rmse":
        w_sabr = 1/(sabr_rmse + 1e-6); w_ssvi = 1/(ssvi_rmse + 1e-6)
    else:
        # softmax on RMSE
        t = settings.ENSEMBLE.softmax_temp
        w_sabr = math.exp(-sabr_rmse/t); w_ssvi = math.exp(-ssvi_rmse/t)
    s = w_sabr + w_ssvi
    w_sabr /= s; w_ssvi /= s

    # Apply min weight & dominance cap
    min_w = settings.ENSEMBLE.min_weight
    dom_cap = settings.ENSEMBLE.dominance_cap
    w_sabr = max(w_sabr, min_w)
    w_ssvi = max(w_ssvi, min_w)
    s = w_sabr + w_ssvi
    w_sabr /= s; w_ssvi /= s
    if w_sabr > dom_cap:
        w_sabr = dom_cap; w_ssvi = 1 - dom_cap
    if w_ssvi > dom_cap:
        w_ssvi = dom_cap; w_sabr = 1 - dom_cap
    return {"sabr":w_sabr,"ssvi":w_ssvi}

def _derived_metrics_from_nodes(vol25: float, vol75: float, vol50: float):
    skew = vol25 - vol75
    curvature = 0.5*(vol25 + vol75) - vol50
    return skew, curvature

# ---- Blending Core ----

def blend_bucket(ccy, expiry, tenor):
    sabr_run, ssvi_run = _latest_models(ccy, expiry, tenor)
    if not (sabr_run or ssvi_run):
        return

    # Collect node vols
    sabr_nodes = _fetch_node_vols(sabr_run["id"]) if sabr_run else {}
    ssvi_nodes = _fetch_node_vols(ssvi_run["id"]) if ssvi_run else {}

    # If neither has ATM(50D) we cannot form ensemble metrics
    if not (("ATM" in sabr_nodes or "50D" in sabr_nodes or "ATM" in ssvi_nodes or "50D" in ssvi_nodes)):
        return

    weights = _weights(sabr_run, ssvi_run)

    # Extract required deltas (per model)
    model_components = []
    for model_name, run_row, node_map in (("sabr",sabr_run,sabr_nodes), ("ssvi",ssvi_run,ssvi_nodes)):
        if run_row and weights.get(model_name,0)>0:
            v25, v75, v50, rationale = _select_required_nodes(node_map)
            skew, curvature = _derived_metrics_from_nodes(v25, v75, v50)
            model_components.append(dict(
                model=model_name,
                weight=weights[model_name],
                vol25=v25, vol75=v75, vol50=v50,
                atm=v50,
                skew=skew, curvature=curvature,
                rationale=rationale,
                rmse=run_row["rmse"]
            ))

    if not model_components:
        return

    # Weighted blended vols at each delta
    blend_vol25 = sum(c["weight"]*c["vol25"] for c in model_components)
    blend_vol75 = sum(c["weight"]*c["vol75"] for c in model_components)
    blend_vol50 = sum(c["weight"]*c["vol50"] for c in model_components)

    blended_skew, blended_curv = _derived_metrics_from_nodes(blend_vol25, blend_vol75, blend_vol50)
    blended_atm = blend_vol50

    # Dispersion on derived metrics
    def wvar(key):
        mean = blended_atm if key=="atm" else (blended_skew if key=="skew" else blended_curv)
        return sum(c["weight"]*(c[key]-mean)**2 for c in model_components)

    dispersion = {
        "atm": math.sqrt(max(0.0, wvar("atm"))),
        "skew": math.sqrt(max(0.0, wvar("skew"))),
        "curvature": math.sqrt(max(0.0, wvar("curvature")))
    }

    # Confidence heuristic
    rel_disp_atm = dispersion["atm"] / max(blended_atm, 1e-6)
    confidence = "high"
    rationale_list = []
    if rel_disp_atm > settings.ENSEMBLE.disagreement_z_cap:
        confidence = "medium"
        rationale_list.append("model_dispersion")
    # If only one model, maybe downgrade less
    if len(model_components)==1:
        rationale_list.append("single_model")
        # Keep high if RMSE small; else medium
        if model_components[0]["rmse"] > 0.75:
            confidence="medium"

    # Provenance hash
    prov_hash = hashlib.sha1(f"{ccy}-{expiry}-{tenor}-{blended_atm:.6f}-{blended_skew:.6f}-{blended_curv:.6f}".encode()).hexdigest()

    # Persist
    con=sqlite3.connect(settings.DB_PATH)
    now=datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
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
             json.dumps(dict(model_notes=[c["rationale"] for c in model_components], ensemble=rationale_list,
                             node_keys_used=dict(
                                 atm=ATM_PREFERENCE, payer25=PAYER25_PREFERENCE, receiver25=RECEIVER25_PREFERENCE))),
             prov_hash))
    con.close()