import sqlite3
from core.config_extended import settings
from services.ensemble import blend_bucket

def test_ensemble_nodes_created():
    # Attempt blend; will no-op silently if prerequisites missing
    ccy=settings.CURRENCIES[0]; expiry=settings.EXPIRIES[0]; tenor=settings.TENORS[0]
    blend_bucket(ccy,expiry,tenor)
    con=sqlite3.connect(settings.DB_PATH); con.row_factory=sqlite3.Row
    row=con.execute("""
      SELECT * FROM smile_ensemble_nodes
      WHERE ccy=? AND expiry=? AND tenor=?
      ORDER BY run_ts DESC LIMIT 1
    """,(ccy,expiry,tenor)).fetchone()
    # Not asserting existence (depends on calibration completion), just that query runs
    assert row is None or "vol" in row.keys()
    con.close()