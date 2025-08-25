# UPDATED minimal snapshot builder referencing metric_history; add confidence placeholder
import sqlite3, datetime
from core.config_extended import settings
from services.confidence import score_confidence

def build_snapshot(metric: str, ccy: str):
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    expiries = settings.EXPIRIES
    tenors = settings.TENORS
    now = datetime.datetime.utcnow().replace(microsecond=0).isoformat()+"Z"
    cells=[]
    for e in expiries:
        for t in tenors:
            cur = con.execute("""
              SELECT level, ts FROM metric_history
              WHERE ccy=? AND expiry=? AND tenor=? AND metric=?
              ORDER BY ts DESC LIMIT 2
            """,(ccy,e,t,metric))
            rows = cur.fetchall()
            if not rows: continue
            level = rows[0]["level"]
            change = 0.0
            if len(rows)>1:
                change = level - rows[1]["level"]
            # mock confidence factors
            sources=2
            stale=False
            rmse=0.3
            jump=0.05
            conf, factors = score_confidence(sources, rmse, jump, stale)
            # rolling stats
            cur2 = con.execute("""
              SELECT avg(level) AS m, 
                 CASE WHEN count(*)>1 THEN sqrt(max(0.0001,(sum(level*level)-(sum(level)*sum(level))/count(*))/(count(*)-1)))
                 ELSE 0.0001 END AS s
              FROM metric_history
              WHERE ccy=? AND expiry=? AND tenor=? AND metric=? 
                AND ts >= datetime('now','-{} days')
            """.format(settings.ROLLING_DAYS),(ccy,e,t,metric))
            stat = cur2.fetchone()
            mean, std = stat["m"] or 0.0, stat["s"] or 0.0001
            z = (level - mean)/std if std>0 else 0.0
            z = max(-3,min(3,z))
            cells.append(dict(
                expiry=e, tenor=t, value=z, level=level, change_dod=change,
                confidence=conf, stale=stale, why="demo", sources=sources,
                last_update=rows[0]["ts"]
            ))
    con.close()
    return {
        "as_of": now,
        "currency": ccy,
        "metric": metric,
        "unit":"zscore",
        "expiries":expiries,
        "tenors":tenors,
        "cells":cells
    }