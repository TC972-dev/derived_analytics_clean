import sqlite3, os
from core.config_extended import settings

MIGRATIONS_DIR = "./migrations"

BASE_MIGRATION = """-- 20250821_add_advanced_tables.sql
CREATE TABLE IF NOT EXISTS smile_run (
  id INTEGER PRIMARY KEY,
  run_ts TEXT NOT NULL,
  ccy TEXT NOT NULL,
  expiry TEXT NOT NULL,
  tenor TEXT NOT NULL,
  model TEXT NOT NULL,
  model_version TEXT NOT NULL,
  params_json TEXT NOT NULL,
  rmse REAL NOT NULL,
  noarb_score REAL NOT NULL,
  jump_penalty REAL NOT NULL,
  composite_score REAL NOT NULL,
  score_gap REAL,
  champion INTEGER NOT NULL DEFAULT 0,
  scoring_components_json TEXT,
  input_hash TEXT NOT NULL,
  prev_run_id INTEGER
);
CREATE INDEX IF NOT EXISTS idx_smile_run_bucket_ts ON smile_run (ccy, expiry, tenor, run_ts);
CREATE INDEX IF NOT EXISTS idx_smile_run_champion ON smile_run (champion);

CREATE TABLE IF NOT EXISTS smile_nodes (
  id INTEGER PRIMARY KEY,
  run_id INTEGER NOT NULL,
  ccy TEXT NOT NULL,
  expiry TEXT NOT NULL,
  tenor TEXT NOT NULL,
  node_type TEXT NOT NULL,
  node_key TEXT NOT NULL,
  strike REAL,
  offset_bp REAL,
  payer_delta REAL,
  receiver_delta REAL,
  vol REAL NOT NULL,
  confidence TEXT,
  confidence_factors_json TEXT,
  created_ts TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_smile_nodes_bucket ON smile_nodes (ccy, expiry, tenor, node_type);

CREATE TABLE IF NOT EXISTS basis_snapshot (
  id INTEGER PRIMARY KEY,
  ts TEXT NOT NULL,
  ccy TEXT NOT NULL,
  expiry TEXT NOT NULL,
  tenor TEXT NOT NULL,
  basis_type TEXT NOT NULL,
  swaption_vol REAL NOT NULL,
  replicated_vol REAL,
  basis_bp REAL,
  zscore REAL,
  inputs_json TEXT NOT NULL,
  quality_flag TEXT
);
CREATE INDEX IF NOT EXISTS idx_basis_bucket_ts ON basis_snapshot (ccy, expiry, tenor, basis_type, ts);

CREATE TABLE IF NOT EXISTS cms_regression (
  id INTEGER PRIMARY KEY,
  ts TEXT NOT NULL,
  ccy TEXT NOT NULL,
  cms_tenor TEXT NOT NULL,
  expiry TEXT NOT NULL,
  dependent_vol REAL NOT NULL,
  betas_json TEXT NOT NULL,
  intercept REAL NOT NULL DEFAULT 0,
  residual REAL NOT NULL,
  residual_z REAL,
  r2 REAL,
  window_days INTEGER NOT NULL,
  status TEXT
);
CREATE INDEX IF NOT EXISTS idx_cms_bucket_ts ON cms_regression (ccy, cms_tenor, expiry, ts);

CREATE TABLE IF NOT EXISTS smile_alerts (
  id INTEGER PRIMARY KEY,
  ts TEXT NOT NULL,
  ccy TEXT NOT NULL,
  expiry TEXT NOT NULL,
  tenor TEXT NOT NULL,
  alert_type TEXT NOT NULL,
  severity TEXT NOT NULL,
  details_json TEXT,
  run_id INTEGER
);
CREATE INDEX IF NOT EXISTS idx_smile_alerts_bucket_ts ON smile_alerts (ccy, expiry, tenor, ts);

CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY,
  ts TEXT NOT NULL,
  component TEXT NOT NULL,
  entity_id INTEGER,
  action TEXT NOT NULL,
  hash TEXT,
  meta_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_audit_component_ts ON audit_log (component, ts);
"""

def apply_base():
    os.makedirs(os.path.dirname(settings.DB_PATH), exist_ok=True)
    con = sqlite3.connect(settings.DB_PATH)
    with con:
        con.executescript(BASE_MIGRATION)
    con.close()

if __name__ == "__main__":
    apply_base()
    print("Migration applied.")