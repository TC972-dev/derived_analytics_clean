from governance.calendar_penalty import compute_penalty_for_expiry
from core.config import settings
import sqlite3, os, tempfile
import json

def test_compute_penalty_for_expiry(monkeypatch):
    # Setup temp DB
    tmp = tempfile.NamedTemporaryFile(delete=False)
    monkeypatch.setenv("DB_PATH", tmp.name)
    from importlib import reload
    import core.config as cfg; reload(cfg)
    from core.config import settings as s

    conn = sqlite3.connect(s.DB_PATH)
    conn.executescript("""
    CREATE TABLE calendar_arb_flags(
      id INTEGER PRIMARY KEY,
      ccy TEXT, tenor TEXT, node_key TEXT,
      earlier_expiry TEXT, later_expiry TEXT,
      earlier_total_var REAL, later_total_var REAL,
      violation_tv REAL, violation_pct REAL,
      severity TEXT, detected_ts TEXT,
      repaired INTEGER, repair_id INTEGER,
      run_group_id TEXT, details_json TEXT
    );
    """)
    conn.execute("""
      INSERT INTO calendar_arb_flags
      (ccy,tenor,node_key,earlier_expiry,later_expiry,earlier_total_var,later_total_var,
       violation_tv,violation_pct,severity,detected_ts,repaired,run_group_id,details_json)
       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """,("EUR","10Y","ATM","3M","6M",1.0,0.95,0.05,0.05,"warn","2025-08-20T10:00:00Z",0,"EUR-10Y","{}"))
    conn.commit()
    conn.close()

    # Enable weight
    monkeypatch.setenv("CAL_ARB_W_CALENDAR","0.1")
    reload(cfg)
    from core.config import settings as s2
    from governance.calendar_penalty import compute_penalty_for_expiry as cpe
    p = cpe("EUR","10Y","6M")
    assert p > 0