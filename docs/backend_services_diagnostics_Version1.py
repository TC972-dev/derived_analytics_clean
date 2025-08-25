import sqlite3, json
from core.config_extended import settings

def latest_smile_runs(limit=50):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    cur=con.execute("""
      SELECT * FROM smile_run ORDER BY run_ts DESC LIMIT ?
    """,(limit,))
    rows=[dict(r) for r in cur.fetchall()]
    con.close(); return rows

def latest_basis(ccy=None, limit=50):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    if ccy:
        cur=con.execute("""
          SELECT * FROM basis_snapshot WHERE ccy=? ORDER BY ts DESC LIMIT ?
        """,(ccy,limit))
    else:
        cur=con.execute("""
          SELECT * FROM basis_snapshot ORDER BY ts DESC LIMIT ?
        """,(limit,))
    rows=[dict(r) for r in cur.fetchall()]
    con.close(); return rows

def diagnostics_summary():
    return {
        "smile_runs": latest_smile_runs(10),
        "basis": latest_basis(limit=10)
    }