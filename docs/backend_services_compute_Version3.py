"""
(Modified) Snapshot builder: integrates confidence engine & calendar factors, per-cell flags.
"""
from __future__ import annotations
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timezone, timedelta
import sqlite3

from core.config import settings
from core import db
from services.confidence import compute_confidence

REQUIRED_NODES = {
    "atm": ["ATM"],
    "skew": ["25R", "25P"],
    "curvature": ["ATM", "25R", "25P"]
}

def _conn():
    c = sqlite3.connect(settings.DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c

def _iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def _latest_metric_row(ccy: str, expiry: str, tenor: str, metric: str):
    with _conn() as c:
        return c.execute("""
            SELECT level, ts FROM metric_history
             WHERE ccy=? AND expiry=? AND tenor=? AND metric=?
             ORDER BY ts DESC LIMIT 1
        """, (ccy, expiry, tenor, metric)).fetchone()

def _prev_day_level(ccy, expiry, tenor, metric) -> Optional[float]:
    with _conn() as c:
        rows = c.execute("""
            SELECT level FROM metric_history
             WHERE ccy=? AND expiry=? AND tenor=? AND metric=?
             ORDER BY ts DESC LIMIT 2
        """, (ccy, expiry, tenor, metric)).fetchall()
        if len(rows) == 2:
            return float(rows[1]["level"])
    return None

def _champion_run_id(ccy, expiry, tenor) -> Optional[int]:
    with _conn() as c:
        r = c.execute("""
            SELECT id FROM smile_run
             WHERE ccy=? AND expiry=? AND tenor=? AND champion=1
             ORDER BY run_ts DESC LIMIT 1
        """, (ccy, expiry, tenor)).fetchone()
        return int(r["id"]) if r else None

def _raw_nodes(run_id: int) -> Dict[str, float]:
    if run_id is None:
        return {}
    with _conn() as c:
        return {r["node_key"]: float(r["vol"]) for r in c.execute("""
            SELECT node_key, vol FROM smile_nodes WHERE run_id=?
        """, (run_id,)).fetchall()}

def _repaired_nodes(ccy: str, tenor: str, expiry: str) -> Dict[str, float]:
    if not (settings.CAL_ARB_ENABLED and settings.CAL_ARB_ADOPT_REPAIRED and settings.CAL_ARB_MODE in ("repair","shadow")):
        return {}
    with _conn() as c:
        rep_map = {}
        for r in c.execute("""
           SELECT node_key, repaired_vol
             FROM calendar_arb_repair
            WHERE ccy=? AND tenor=? AND expiry=?
            ORDER BY created_ts DESC
        """, (ccy, tenor, expiry)).fetchall():
            if r["node_key"] not in rep_map:
                rep_map[r["node_key"]] = float(r["repaired_vol"])
        return rep_map

def _effective_nodes(raw, repaired):
    merged = raw.copy()
    merged.update(repaired)
    return merged

def _recompute(metric: str, nodes: Dict[str, float]) -> Optional[float]:
    try:
        if metric == "atm":
            return nodes["ATM"]
        if metric == "skew":
            return nodes["25R"] - nodes["25P"]
        if metric == "curvature":
            return 0.5*(nodes["25R"] + nodes["25P"]) - nodes["ATM"]
    except KeyError:
        return None
    return None

def _rolling_stats(ccy, expiry, tenor, metric) -> Tuple[float,float]:
    try:
        return db.rolling_stats(ccy, expiry, tenor, metric, settings.ROLLING_DAYS)
    except Exception:
        with _conn() as c:
            r = c.execute("""
                SELECT avg(level) AS mean,
                       CASE WHEN count(*)>1 THEN
                          sqrt( max(0.0001,(sum(level*level)-(sum(level)*sum(level))/count(*))/(count(*)-1) ))
                       ELSE 0.0001 END AS std
                  FROM metric_history
                 WHERE ccy=? AND expiry=? AND tenor=? AND metric=?
                   AND ts >= datetime('now','-? days')
            """, (ccy, expiry, tenor, metric, settings.ROLLING_DAYS)).fetchone()
            return float(r["mean"] or 0.0), float(r["std"] or 0.0001)

def _clamp(z: float) -> float:
    return 3.0 if z>3 else -3.0 if z<-3 else z

def _sources(ccy, expiry, tenor):
    with _conn() as c:
        r = c.execute("""
            SELECT COUNT(DISTINCT source) AS cnt,
                   SUM(firm) AS firm_cnt
              FROM quotes
             WHERE ccy=? AND expiry=? AND tenor=? AND ts >= datetime('now','-1 hour')
        """,(ccy,expiry,tenor)).fetchone()
        return int(r["cnt"] or 0), int(r["firm_cnt"] or 0)

def _calendar_factors(ccy: str, tenor: str, expiry: str):
    if not settings.CAL_ARB_ENABLED:
        return {}
    with _conn() as c:
        # unrepaired severe for this expiry as later_expiry
        r = c.execute("""
           SELECT COUNT(*) AS sev
             FROM calendar_arb_flags
            WHERE ccy=? AND tenor=? AND later_expiry=? AND repaired=0 AND severity='severe'
        """,(ccy,tenor,expiry)).fetchone()
        sev = int(r["sev"] or 0)
        rows = c.execute("""
           SELECT MAX(adjustment_vol_bp) AS max_adj
             FROM calendar_arb_repair
            WHERE ccy=? AND tenor=? AND expiry=?
        """,(ccy,tenor,expiry)).fetchone()
        max_adj = float(rows["max_adj"]) if rows and rows["max_adj"] is not None else 0.0
        # violation ratio overall (approx)
        total_flags = c.execute("""
          SELECT COUNT(*) AS cnt FROM calendar_arb_flags
           WHERE ccy=? AND tenor=? AND repaired=0
        """,(ccy,tenor)).fetchone()["cnt"] or 0
        n_exp = len(settings.EXPIRIES)
        possible_pairs = (n_exp -1)* n_exp /2 * len(settings.CAL_ARB_NODE_KEYS)
        ratio = (total_flags/possible_pairs) if possible_pairs>0 else 0.0
    return {
        "unrepaired_severe": sev,
        "max_adj_bp": max_adj,
        "violation_ratio": ratio,
        "confirm_cycles": settings.CAL_ARB_CONFIRM_CYCLES
    }

def build_snapshot(metric: str, ccy: str) -> Dict:
    expiries = settings.EXPIRIES
    tenors = settings.TENORS
    adoption = settings.CAL_ARB_ENABLED and settings.CAL_ARB_ADOPT_REPAIRED and settings.CAL_ARB_MODE in ("repair","shadow")
    cells: List[Dict] = []
    adjusted_cells = 0

    for expiry in expiries:
        for tenor in tenors:
            latest = _latest_metric_row(ccy, expiry, tenor, metric)
            if not latest:
                continue
            base_level = float(latest["level"])
            last_ts = latest["ts"]
            run_id = _champion_run_id(ccy, expiry, tenor)
            raw_nodes = _raw_nodes(run_id)
            repaired_nodes = _repaired_nodes(ccy, tenor, expiry)
            effective = _effective_nodes(raw_nodes, repaired_nodes)
            needed = REQUIRED_NODES.get(metric, [])
            has_all = all(k in effective for k in needed)
            recomputed = _recompute(metric, effective) if has_all else None
            adopted_level = recomputed if (adoption and recomputed is not None) else base_level
            calendar_adjusted = adoption and recomputed is not None and any(k in repaired_nodes for k in needed)
            if calendar_adjusted:
                adjusted_cells += 1

            prev = _prev_day_level(ccy, expiry, tenor, metric)
            change_dod = adopted_level - prev if prev is not None else 0.0

            mean, std = _rolling_stats(ccy, expiry, tenor, metric)
            if std < 0.0001: std = 0.0001
            z = _clamp((adopted_level - mean)/std)

            # Age / stale
            stale_threshold = datetime.now(timezone.utc) - timedelta(minutes=45)
            try:
                ts_dt = datetime.fromisoformat(last_ts.replace("Z",""))
                stale = ts_dt.replace(tzinfo=timezone.utc) < stale_threshold
            except Exception:
                stale = False

            sources_total, sources_firm = _sources(ccy, expiry, tenor)
            cal_factors = _calendar_factors(ccy, tenor, expiry) if adoption or settings.CAL_ARB_ENABLED else {}
            confidence = compute_confidence({
                "sources_total": sources_total,
                "sources_firm": sources_firm,
                "age_seconds": 0,  # could compute difference
                "calendar": cal_factors,
                "stale": stale
            })

            cells.append({
                "expiry": expiry,
                "tenor": tenor,
                "value": round(z,3),
                "level": round(adopted_level,6),
                "change_dod": round(change_dod,6),
                "confidence": confidence,
                "stale": stale,
                "why": "; ".join(
                    p for p in [
                        "calendar_adjusted" if calendar_adjusted else None,
                        "stale" if stale else None
                    ] if p
                ) or None,
                "sources": sources_total,
                "last_update": last_ts,
                "calendar_adjusted": calendar_adjusted,
                "calendar_adj_nodes": [k for k in needed if k in repaired_nodes] if calendar_adjusted else []
            })

    return {
        "as_of": _iso_now(),
        "currency": ccy,
        "metric": metric,
        "unit": "zscore",
        "expiries": expiries,
        "tenors": tenors,
        "cells": cells,
        "stats": {
            "mean_window": f"{settings.ROLLING_DAYS}d",
            "std_window": f"{settings.ROLLING_DAYS}d",
            "calendar_adopted": adoption,
            "calendar_adjusted_cells": adjusted_cells
        }
    }