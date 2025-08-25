import os, sqlite3, threading
from datetime import datetime, timezone
from core.config import settings

os.makedirs(os.path.dirname(settings.DB_PATH), exist_ok=True)
_lock = threading.Lock()

def conn():
    c = sqlite3.connect(settings.DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c

def init():
    with _lock, conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY,
            ts TEXT NOT NULL,
            ccy TEXT NOT NULL,
            expiry TEXT NOT NULL,
            tenor TEXT NOT NULL,
            kind TEXT NOT NULL, -- 'atm' | 'payer25' | 'receiver25'
            level REAL NOT NULL, -- in normal vol
            source TEXT NOT NULL, -- 'mock' or venue name
            firm INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS metric_history (
            id INTEGER PRIMARY KEY,
            ts TEXT NOT NULL,
            ccy TEXT NOT NULL,
            expiry TEXT NOT NULL,
            tenor TEXT NOT NULL,
            metric TEXT NOT NULL, -- atm | skew | curvature
            level REAL NOT NULL   -- level in nvol (or diff for RR/BF)
        );
        CREATE INDEX IF NOT EXISTS idx_quotes_ts ON quotes (ts);
        CREATE INDEX IF NOT EXISTS idx_quotes_bucket ON quotes (ccy, expiry, tenor, kind);
        CREATE INDEX IF NOT EXISTS idx_hist_bucket ON metric_history (ccy, expiry, tenor, metric, ts);

        -- Basis snapshots (replication residuals), minimal schema
        CREATE TABLE IF NOT EXISTS basis_snapshot (
            id INTEGER PRIMARY KEY,
            ts TEXT NOT NULL,
            ccy TEXT NOT NULL,
            expiry TEXT NOT NULL,
            tenor TEXT NOT NULL,
            basis_type TEXT NOT NULL,         -- 'event_premium' | 'calendar_forward'
            swaption_vol REAL NOT NULL,       -- implied ATM vol (for event_premium) or long-expiry vol (for calendar_forward trace)
            replicated_vol REAL,              -- background vol (event) or forward vol (calendar)
            basis_bp REAL,                    -- difference in nvol: imp - bg (event) or fwd - realized_fwd (calendar)
            zscore REAL,                      -- rolling z of basis_bp (optional if insufficient history)
            inputs_json TEXT NOT NULL,        -- parameters used
            quality_flag TEXT                 -- 'ok','sparse','invalid'
        );
        CREATE INDEX IF NOT EXISTS idx_basis_bucket_ts ON basis_snapshot (ccy, expiry, tenor, basis_type, ts);
        """)
init()

def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def insert_quote(ts, ccy, expiry, tenor, kind, level, source, firm):
    with _lock, conn() as c:
        c.execute(
            "INSERT INTO quotes (ts,ccy,expiry,tenor,kind,level,source,firm) VALUES (?,?,?,?,?,?,?,?)",
            (ts, ccy, expiry, tenor, kind, level, source, 1 if firm else 0)
        )

def recent_quotes(ccy, expiry, tenor, window_seconds=3600):
    with _lock, conn() as c:
        cur = c.execute("""
            SELECT * FROM quotes
            WHERE ccy=? AND expiry=? AND tenor=?
            AND ts >= datetime('now','-{} seconds')
        """.format(window_seconds), (ccy, expiry, tenor))
        return [dict(r) for r in cur.fetchall()]

def insert_metric(ts, ccy, expiry, tenor, metric, level):
    with _lock, conn() as c:
        c.execute(
            "INSERT INTO metric_history (ts,ccy,expiry,tenor,metric,level) VALUES (?,?,?,?,?,?)",
            (ts, ccy, expiry, tenor, metric, level)
        )

def rolling_stats(ccy, expiry, tenor, metric, days):
    with _lock, conn() as c:
        cur = c.execute("""
            SELECT avg(level) AS mean, 
                   CASE WHEN count(*)>1 THEN
                        sqrt( max(0.0001, (sum(level*level) - (sum(level)*sum(level))/count(*)) / (count(*)-1) ))
                   ELSE 0.0001 END AS std
            FROM metric_history
            WHERE ccy=? AND expiry=? AND tenor=? AND metric=? 
              AND ts >= datetime('now','-{} days')
        """.format(days), (ccy, expiry, tenor, metric))
        row = cur.fetchone()
        return float(row["mean"] or 0.0), float(row["std"] or 0.0001)

def last_level(ccy, expiry, tenor, metric):
    with _lock, conn() as c:
        cur = c.execute("""
            SELECT level FROM metric_history
            WHERE ccy=? AND expiry=? AND tenor=? AND metric=?
            ORDER BY ts DESC LIMIT 1
        """, (ccy, expiry, tenor, metric))
        r = cur.fetchone()
        return float(r["level"]) if r else None

def insert_basis_snapshot(ts, ccy, expiry, tenor, basis_type, swaption_vol, replicated_vol, basis_bp, zscore, inputs_json, quality_flag):
    with _lock, conn() as c:
        c.execute("""
            INSERT INTO basis_snapshot (ts, ccy, expiry, tenor, basis_type, swaption_vol, replicated_vol, basis_bp, zscore, inputs_json, quality_flag)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (ts, ccy, expiry, tenor, basis_type, swaption_vol, replicated_vol, basis_bp, zscore, inputs_json, quality_flag))
        return c.lastrowid

def rolling_basis_std(ccy, expiry, tenor, basis_type, days=90):
    with _lock, conn() as c:
        cur = c.execute("""
            SELECT 
              CASE WHEN count(*)>1 THEN
                   sqrt( max(1e-6, (sum(basis_bp*basis_bp) - (sum(basis_bp)*sum(basis_bp))/count(*)) / (count(*)-1) ))
              ELSE NULL END AS std
            FROM basis_snapshot
            WHERE ccy=? AND expiry=? AND tenor=? AND basis_type=?
              AND ts >= datetime('now','-{} days')
        """.format(days), (ccy, expiry, tenor, basis_type))
        row = cur.fetchone()
        std = row["std"]
        return float(std) if std is not None else None

def latest_basis(ccy, expiry, tenor, basis_type, limit=1):
    with _lock, conn() as c:
        cur = c.execute("""
            SELECT * FROM basis_snapshot
            WHERE ccy=? AND expiry=? AND tenor=? AND basis_type=?
            ORDER BY ts DESC LIMIT ?
        """, (ccy, expiry, tenor, basis_type, limit))
        return [dict(r) for r in cur.fetchall()]