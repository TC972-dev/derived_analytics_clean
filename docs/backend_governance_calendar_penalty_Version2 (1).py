"""
(Modified) Calendar penalty integration:
- Adds calendar_penalty & calendar_weight to scoring_components_json.
- Attempts to reconstruct original composite from components if possible
  else uses existing composite + weight*penalty.

Requires scoring_components_json to be JSON with keys:
  rmse, noarb, jump, stability, weights{...}

If weights.calendar absent, it is injected.
"""
from __future__ import annotations
import os, json, sqlite3
from typing import Callable, Optional
from core.config import settings

PENALTY_CAP = float(os.getenv("CAL_PENALTY_CAP", "0.10"))

def _conn():
    c = sqlite3.connect(settings.DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c

def compute_penalty_for_expiry(ccy: str, tenor: str, expiry: str) -> float:
    if settings.CAL_ARB_W_CALENDAR <= 0:
        return 0.0
    with _conn() as c:
        row = c.execute("""
           SELECT SUM(violation_pct) AS s
             FROM calendar_arb_flags
            WHERE ccy=? AND tenor=? AND later_expiry=? AND repaired=0
        """,(ccy,tenor,expiry)).fetchone()
        total = float(row["s"]) if row and row["s"] is not None else 0.0
    return min(total, PENALTY_CAP)

def _latest_run_ts(ccy, expiry, tenor):
    with _conn() as c:
        r = c.execute("""
           SELECT run_ts FROM smile_run
            WHERE ccy=? AND expiry=? AND tenor=?
            ORDER BY run_ts DESC LIMIT 1
        """,(ccy,expiry,tenor)).fetchone()
        return r["run_ts"] if r else None

def _runs_for_ts(ccy, expiry, tenor, run_ts):
    with _conn() as c:
        return c.execute("""
           SELECT id, composite_score, scoring_components_json, champion
             FROM smile_run
            WHERE ccy=? AND expiry=? AND tenor=? AND run_ts=?
        """,(ccy,expiry,tenor,run_ts)).fetchall()

def _update_run(run_id: int, new_composite: float, penalty: float, new_sc_json: str):
    with _conn() as c, c:
        c.execute("""
           UPDATE smile_run
              SET calendar_penalty=?, composite_score=?, scoring_components_json=?
            WHERE id=?
        """,(penalty, new_composite, new_sc_json, run_id))

def _reselect(ccy, expiry, tenor, run_ts, alert_cb: Callable[[dict],None]):
    runs = _runs_for_ts(ccy, expiry, tenor, run_ts)
    if len(runs) < 2: return
    best = min(runs, key=lambda r: r["composite_score"])
    current_champion = next((r for r in runs if r["champion"]==1), None)
    if current_champion and current_champion["id"] == best["id"]:
        return
    with _conn() as c, c:
        for r in runs:
            c.execute("UPDATE smile_run SET champion=? WHERE id=?", (1 if r["id"]==best["id"] else 0, r["id"]))
    alert_cb({
        "ccy": ccy,
        "expiry": expiry,
        "tenor": tenor,
        "reason": "calendar_penalty_flip",
        "new_champion_run_id": best["id"]
    })

def apply_calendar_penalties_for_tenor(ccy: str, tenor: str, expiries: list[str], alert_cb=lambda payload: None):
    if settings.CAL_ARB_W_CALENDAR <= 0:
        return
    weight = settings.CAL_ARB_W_CALENDAR
    for expiry in expiries:
        penalty = compute_penalty_for_expiry(ccy, tenor, expiry)
        if penalty <= 0:
            continue
        run_ts = _latest_run_ts(ccy, expiry, tenor)
        if not run_ts: continue
        runs = _runs_for_ts(ccy, expiry, tenor, run_ts)
        for r in runs:
            sc_json = r["scoring_components_json"]
            try:
                data = json.loads(sc_json) if sc_json else {}
            except Exception:
                data = {}
            # Extract components
            rmse = data.get("rmse")
            noarb = data.get("noarb")
            jump = data.get("jump")
            stability = data.get("stability")
            weights = data.get("weights") or {}
            # Insert calendar weight if missing
            if "calendar" not in weights:
                weights["calendar"] = weight
            data["calendar_penalty"] = penalty
            data["weights"] = weights
            # Reconstruct composite if all primary components present
            can_rebuild = all(x is not None for x in [rmse,noarb,jump,stability])
            if can_rebuild:
                # Assume base weights present; fallback to existing ones else neutral
                w_rmse = weights.get("rmse",0.4)
                w_noarb= weights.get("noarb",0.25)
                w_jump = weights.get("jump",0.2)
                w_stab = weights.get("stability",0.15)
                w_cal  = weights.get("calendar", weight)
                new_composite = (w_rmse*rmse + w_noarb*noarb + w_jump*jump + w_stab*stability + w_cal*penalty)
            else:
                new_composite = float(r["composite_score"]) + weight * penalty
            data["composite"] = new_composite
            new_sc_json = json.dumps(data, separators=(",",":"), sort_keys=True)
            _update_run(r["id"], new_composite, penalty, new_sc_json)
        _reselect(ccy, expiry, tenor, run_ts, alert_cb)