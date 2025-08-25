def latest_calendar_flags(limit=50):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    rows=con.execute("""
      SELECT * FROM calendar_arb_flags ORDER BY scan_ts DESC LIMIT ?
    """,(limit,)).fetchall()
    con.close()
    return [dict(r) for r in rows]

def latest_ensemble(limit=50):
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    rows=con.execute("""
      SELECT * FROM smile_ensemble ORDER BY run_ts DESC LIMIT ?
    """,(limit,)).fetchall()
    con.close()
    return [dict(r) for r in rows]

def diagnostics_summary(include_scorecards=False, include_calendar=False, include_ensemble=False):
    base = {
        "smile_runs": latest_smile_runs(20),
        "basis": latest_basis(limit=10)
    }
    if include_scorecards:
        base["scorecards"]=scorecards()
    if include_calendar:
        base["calendar_flags"]=latest_calendar_flags()
    if include_ensemble:
        base["ensemble"]=latest_ensemble()
    return base