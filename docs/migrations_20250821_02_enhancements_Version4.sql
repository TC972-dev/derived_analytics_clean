-- New table: calendar arbitrage flags
CREATE TABLE IF NOT EXISTS calendar_arb_flags (
  id INTEGER PRIMARY KEY,
  scan_ts TEXT NOT NULL,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  model TEXT NOT NULL,              -- sabr / ssvi
  node_key TEXT NOT NULL,           -- 'ATM' (future: multiple deltas)
  maturity_short TEXT NOT NULL,
  maturity_long TEXT NOT NULL,
  w_short REAL NOT NULL,
  w_long REAL NOT NULL,
  violation_bp REAL NOT NULL,       -- (w_short - w_long)*10000
  severity TEXT NOT NULL,           -- info|warn|major
  details_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_cal_arb_tenor ON calendar_arb_flags (ccy, tenor, scan_ts);

-- New table: ensemble blended smiles
CREATE TABLE IF NOT EXISTS smile_ensemble (
  id INTEGER PRIMARY KEY,
  run_ts TEXT NOT NULL,
  ccy TEXT NOT NULL,
  expiry TEXT NOT NULL,
  tenor TEXT NOT NULL,
  blended_atm REAL NOT NULL,
  blended_skew REAL,
  blended_curvature REAL,
  weights_json TEXT NOT NULL,
  dispersion_json TEXT,
  confidence TEXT,
  rationale_json TEXT,
  provenance_hash TEXT
);
CREATE INDEX IF NOT EXISTS idx_smile_ensemble_bucket_ts ON smile_ensemble (ccy, expiry, tenor, run_ts);

-- Optional: extended nodes from interpolation
ALTER TABLE smile_nodes ADD COLUMN source_model TEXT;
ALTER TABLE smile_nodes ADD COLUMN is_interpolated INTEGER DEFAULT 0;