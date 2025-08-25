import sqlite3, datetime
from core.config_extended import settings

def rolling_stats_generic(table: str, value_col: str, where_clause: str, params: tuple, days: int):
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    with con:
        cur = con.execute(f"""
            SELECT {value_col} AS v FROM {table}
            WHERE {where_clause} AND ts >= datetime('now','-{days} days')
        """, params)
        rows = [r["v"] for r in cur.fetchall()]
    con.close()
    if not rows:
        return 0.0, 0.0001
    import math
    n = len(rows)
    mean = sum(rows)/n
    if n == 1:
        return mean, 0.0001
    var = sum((x-mean)**2 for x in rows)/(n-1)
    return mean, math.sqrt(max(var, 0.0001))