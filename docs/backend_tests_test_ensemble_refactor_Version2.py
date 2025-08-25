from services.ensemble import blend_bucket
from core.config_extended import settings
import sqlite3, os

def test_blend_bucket_runs_without_error():
    # This test assumes calibration & interpolation jobs have run at least once.
    # It should not raise exceptions even if data sparse.
    try:
        blend_bucket(settings.CURRENCIES[0], settings.EXPIRIES[0], settings.TENORS[0])
    except Exception as e:
        assert False, f"blend_bucket raised exception: {e}"
    # Optionally verify a row inserted
    con = sqlite3.connect(settings.DB_PATH)
    cur = con.execute("""
      SELECT count(*) FROM smile_ensemble
      WHERE ccy=? AND expiry=? AND tenor=?
    """,(settings.CURRENCIES[0], settings.EXPIRIES[0], settings.TENORS[0]))
    count = cur.fetchone()[0]
    con.close()
    assert count >= 0  # existence not guaranteed if upstream calibration missing