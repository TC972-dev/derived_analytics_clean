import json, sqlite3, math, hashlib, datetime
from core.config_extended import settings
from services.sabr import calibrate_bucket as sabr_calibrate_raw, persist_sabr_run
from services.ssvi import calibrate_ssvi
from services.calendar_arb import calendar_penalty_for_bucket  # new module (defined below)

def composite_score(rmse, noarb, jump, cal_pen):
    cw=settings.COMPOSITE
    return (cw.w_rmse*rmse +
            cw.w_arb*noarb +
            cw.w_jump*jump +
            cw.w_cal*cal_pen)

def _persist_generic(model, version, ccy, expiry, tenor, params_dict,
                     rmse, noarb_score, jump_penalty, cal_penalty, composite,
                     champion, prev_run_id, scoring, input_hash):
    con=sqlite3.connect(settings.DB_PATH)
    now=datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
    scoring["calendar"]=cal_penalty
    with con:
        con.execute("""
          INSERT INTO smile_run (run_ts,ccy,expiry,tenor,model,model_version,params_json,rmse,noarb_score,jump_penalty,composite_score,champion,scoring_components_json,input_hash,prev_run_id)
          VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """,(now,ccy,expiry,tenor,model,version,json.dumps(params_dict),rmse,noarb_score,jump_penalty,composite,1 if champion else 0,json.dumps(scoring),input_hash,prev_run_id))
    con.close()

def calibrate_bucket_pair(ccy, expiry, tenor):
    # SABR calibrate
    prev_sabr = None
    sabr_res = sabr_calibrate_raw(ccy,expiry,tenor, prev_sabr)
    if not sabr_res: return
    cal_pen_sabr = calendar_penalty_for_bucket(ccy, tenor)  # uses previous runs per maturity if available
    sabr_comp = composite_score(sabr_res["rmse"], sabr_res["arb"], sabr_res["jump"], cal_pen_sabr)

    # SSVI calibrate with real multi-delta quotes
    ssvi_res = calibrate_ssvi(ccy,expiry,tenor)
    if ssvi_res:
        cal_pen_ssvi = cal_pen_sabr  # reuse same penalty for now (same bucket)
        ssvi_comp = composite_score(ssvi_res["rmse"], ssvi_res["noarb"], ssvi_res["jump"], cal_pen_ssvi)
    else:
        ssvi_comp = math.inf
        cal_pen_ssvi = 0.0

    champion_model = "sabr" if sabr_comp <= ssvi_comp else "ssvi"

    # Persist SABR
    sabr_hash = hashlib.sha1(f"sabr-{ccy}-{expiry}-{tenor}-{sabr_res['alpha']}-{sabr_res['rho']}-{sabr_res['nu']}".encode()).hexdigest()
    _persist_generic("sabr","sabr_v1.3",ccy,expiry,tenor,
                     dict(alpha=sabr_res["alpha"],rho=sabr_res["rho"],nu=sabr_res["nu"],beta=sabr_res["beta"]),
                     sabr_res["rmse"],sabr_res["arb"],sabr_res["jump"],cal_pen_sabr,sabr_comp,
                     champion_model=="sabr", None,
                     dict(rmse=sabr_res["rmse"],arb=sabr_res["arb"],jump=sabr_res["jump"]),
                     sabr_hash)

    # Persist SSVI
    if ssvi_res:
        ssvi_hash = hashlib.sha1(f"ssvi-{ccy}-{expiry}-{tenor}-{ssvi_res['a']}-{ssvi_res['b']}-{ssvi_res['rho']}-{ssvi_res['m']}-{ssvi_res['sigma']}".encode()).hexdigest()
        _persist_generic("ssvi","ssvi_v0.2",ccy,expiry,tenor,
                         dict(a=ssvi_res["a"],b=ssvi_res["b"],rho=ssvi_res["rho"],m=ssvi_res["m"],sigma=ssvi_res["sigma"]),
                         ssvi_res["rmse"],ssvi_res["noarb"],ssvi_res["jump"],cal_pen_ssvi,ssvi_comp,
                         champion_model=="ssvi", None,
                         dict(rmse=ssvi_res["rmse"],arb=ssvi_res["noarb"],jump=ssvi_res["jump"]),
                         ssvi_hash)

def calibrate_surface_pair():
    for ccy in settings.CURRENCIES:
        for expiry in settings.EXPIRIES:
            for tenor in settings.TENORS:
                calibrate_bucket_pair(ccy,expiry,tenor)