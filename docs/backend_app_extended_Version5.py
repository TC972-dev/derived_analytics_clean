# (Append new endpoint for ensemble bucket comparison)
from fastapi import FastAPI, Query, HTTPException
# ... existing imports ...

@app.get("/api/ensemble/bucket")
def ensemble_bucket(ccy: Ccy, expiry: str, tenor: str):
    # Return latest blended + constituent node vols
    con = sqlite3.connect(settings.DB_PATH)
    con.row_factory = sqlite3.Row
    row = con.execute("""
      SELECT * FROM smile_ensemble
      WHERE ccy=? AND expiry=? AND tenor=?
      ORDER BY run_ts DESC LIMIT 1
    """,(ccy,expiry,tenor)).fetchone()
    if not row:
        con.close()
        raise HTTPException(404,"no blend")
    ensemble = dict(row)
    nodes = con.execute("""
      SELECT node_key, vol, dispersion, constituents_json
      FROM smile_ensemble_nodes
      WHERE ccy=? AND expiry=? AND tenor=?
      ORDER BY run_ts DESC
      LIMIT 50
    """,(ccy,expiry,tenor)).fetchall()
    con.close()
    return {
        "ensemble": ensemble,
        "nodes": [dict(n) for n in nodes]
    }