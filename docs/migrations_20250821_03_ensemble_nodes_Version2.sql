-- Publish blended (ensemble) delta nodes & model divergence alerts

CREATE TABLE IF NOT EXISTS smile_ensemble_nodes (
  id INTEGER PRIMARY KEY,
  run_ts TEXT NOT NULL,
  ccy TEXT NOT NULL,
  expiry TEXT NOT NULL,
  tenor TEXT NOT NULL,
  delta REAL NOT NULL,              -- e.g. 0.10,0.25,0.50,0.75,0.90
  node_key TEXT NOT NULL,           -- '10D','25D','50D','75D','90D'
  vol REAL NOT NULL,                -- blended normal vol
  weights_json TEXT NOT NULL,       -- model weights at time of blend
  dispersion REAL,                  -- weighted std of constituent vols for this delta
  constituents_json TEXT NOT NULL,  -- [{model,vol,weight}]
  provenance_hash TEXT,
  created_ts TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_smile_ensemble_nodes_bucket ON smile_ensemble_nodes (ccy, expiry, tenor, run_ts);
CREATE INDEX IF NOT EXISTS idx_smile_ensemble_nodes_key ON smile_ensemble_nodes (node_key);

-- Add alert_type MODEL_DIVERGENCE inserted via existing smile_alerts table.
-- (No schema change needed; ensure alert_type values documented.)