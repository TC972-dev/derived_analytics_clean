# Calendar No‑Arbitrage Migration Script

**File**: `migrations/YYYYMMDD_01_calendar_noarb_extension.sql`  
**Purpose**: Add calendar arbitrage detection tables and columns  
**Dependencies**: Existing smile_run table  

## Migration Script

```sql
-- Calendar No‑Arbitrage Extension Migration
-- Run before enabling CAL_ARB_ENABLED=true

BEGIN TRANSACTION;

-- Table: calendar_arb_flags
-- Purpose: Store violation instances before repair (raw detection)
CREATE TABLE IF NOT EXISTS calendar_arb_flags (
  id INTEGER PRIMARY KEY,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  node_key TEXT NOT NULL,          -- 'ATM','25P','25R','10P','10R','ATM+25bp' ...
  earlier_expiry TEXT NOT NULL,
  later_expiry TEXT NOT NULL,
  earlier_total_var REAL NOT NULL,
  later_total_var REAL NOT NULL,
  violation_tv REAL NOT NULL,      -- earlier_total_var - later_total_var (>0)
  violation_pct REAL NOT NULL,     -- violation_tv / earlier_total_var
  severity TEXT NOT NULL,          -- info|warn|severe
  detected_ts TEXT NOT NULL,
  repaired INTEGER NOT NULL DEFAULT 0,
  repair_id INTEGER,
  run_group_id TEXT NOT NULL,      -- unique grouping tag (currency-tenor batch timestamp)
  details_json TEXT                -- {eps:, threshold:, reason:}
);

-- Index for efficient queries by currency-tenor and date
CREATE INDEX IF NOT EXISTS idx_cal_arb_ccy_tenor ON calendar_arb_flags (ccy, tenor, detected_ts);

-- Index for cleanup operations
CREATE INDEX IF NOT EXISTS idx_cal_arb_detected_ts ON calendar_arb_flags (detected_ts);

-- Index for run group queries
CREATE INDEX IF NOT EXISTS idx_cal_arb_run_group ON calendar_arb_flags (run_group_id);

-- Table: calendar_arb_repair
-- Purpose: Store adjusted (repaired) node vols after isotonic smoothing
CREATE TABLE IF NOT EXISTS calendar_arb_repair (
  id INTEGER PRIMARY KEY,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  node_key TEXT NOT NULL,
  expiry TEXT NOT NULL,
  raw_vol REAL NOT NULL,
  repaired_vol REAL NOT NULL,
  raw_total_var REAL NOT NULL,
  repaired_total_var REAL NOT NULL,
  adjustment_vol_bp REAL NOT NULL,    -- (repaired_vol - raw_vol)*10000 (bp of vol)
  adjustment_tv REAL NOT NULL,        -- total variance delta
  run_group_id TEXT NOT NULL,
  method TEXT NOT NULL,               -- 'isotonic_upward'
  created_ts TEXT NOT NULL,
  factors_json TEXT                   -- {monotonic_segments:, tv_order:..., penalty_weight:...}
);

-- Index for snapshot building queries
CREATE INDEX IF NOT EXISTS idx_cal_repair_ccy_tenor ON calendar_arb_repair (ccy, tenor, expiry);

-- Index for cleanup operations
CREATE INDEX IF NOT EXISTS idx_cal_repair_created_ts ON calendar_arb_repair (created_ts);

-- Index for run group queries  
CREATE INDEX IF NOT EXISTS idx_cal_repair_run_group ON calendar_arb_repair (run_group_id);

-- Index for node-specific queries
CREATE INDEX IF NOT EXISTS idx_cal_repair_node ON calendar_arb_repair (ccy, tenor, node_key);

-- Table: calendar_arb_summary (Optional)
-- Purpose: Aggregated daily violation metrics for KPI support
CREATE TABLE IF NOT EXISTS calendar_arb_summary (
  id INTEGER PRIMARY KEY,
  date TEXT NOT NULL,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  nodes_checked INTEGER NOT NULL,
  violation_count INTEGER NOT NULL,
  severe_count INTEGER NOT NULL,
  avg_adjustment_vol_bp REAL,
  max_adjustment_vol_bp REAL,
  generated_ts TEXT NOT NULL
);

-- Index for KPI queries
CREATE INDEX IF NOT EXISTS idx_cal_summary_date_ccy ON calendar_arb_summary (date, ccy);

-- Column Addition: smile_run.calendar_penalty
-- Purpose: Store calendar penalty component for composite scoring
ALTER TABLE smile_run ADD COLUMN calendar_penalty REAL NOT NULL DEFAULT 0;

-- Constraints and Validation
-- Ensure severity values are valid
CREATE TRIGGER IF NOT EXISTS validate_calendar_severity
  BEFORE INSERT ON calendar_arb_flags
  WHEN NEW.severity NOT IN ('info', 'warn', 'severe')
  BEGIN
    SELECT RAISE(ABORT, 'Invalid severity: must be info, warn, or severe');
  END;

-- Ensure violation_pct is non-negative
CREATE TRIGGER IF NOT EXISTS validate_violation_pct
  BEFORE INSERT ON calendar_arb_flags
  WHEN NEW.violation_pct < 0
  BEGIN
    SELECT RAISE(ABORT, 'violation_pct must be non-negative');
  END;

-- Ensure adjustment_vol_bp is reasonable (not extreme)
CREATE TRIGGER IF NOT EXISTS validate_adjustment_bp
  BEFORE INSERT ON calendar_arb_repair
  WHEN ABS(NEW.adjustment_vol_bp) > 1000  -- 100bp limit
  BEGIN
    SELECT RAISE(ABORT, 'adjustment_vol_bp exceeds reasonable limits');
  END;

COMMIT;
```

## Rollback Script

```sql
-- Rollback Calendar No‑Arbitrage Extension
-- WARNING: This will delete all calendar data

BEGIN TRANSACTION;

-- Remove triggers
DROP TRIGGER IF EXISTS validate_calendar_severity;
DROP TRIGGER IF EXISTS validate_violation_pct;
DROP TRIGGER IF EXISTS validate_adjustment_bp;

-- Remove tables
DROP TABLE IF EXISTS calendar_arb_summary;
DROP TABLE IF EXISTS calendar_arb_repair;
DROP TABLE IF EXISTS calendar_arb_flags;

-- Remove column (SQLite doesn't support DROP COLUMN, so we recreate table)
-- This is destructive - consider leaving column with DEFAULT 0
-- ALTER TABLE smile_run DROP COLUMN calendar_penalty;  -- Not supported in SQLite

COMMIT;
```

## Pre-Migration Checklist

- [ ] Database backup completed
- [ ] Sufficient disk space (estimate +10% for indexes)
- [ ] Application downtime scheduled (if required)
- [ ] CAL_ARB_ENABLED=false confirmed in config
- [ ] Migration tested on staging environment

## Post-Migration Verification

```sql
-- Verify tables created
SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'calendar_arb%';

-- Verify indexes created
SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_cal%';

-- Verify column added
PRAGMA table_info(smile_run);

-- Test insert (should succeed)
INSERT INTO calendar_arb_flags (
  ccy, tenor, node_key, earlier_expiry, later_expiry,
  earlier_total_var, later_total_var, violation_tv, violation_pct,
  severity, detected_ts, run_group_id
) VALUES (
  'EUR', '10Y', 'ATM', '3M', '6M',
  0.005, 0.004, 0.001, 0.2,
  'warn', datetime('now'), 'TEST-RUN-001'
);

-- Clean up test data
DELETE FROM calendar_arb_flags WHERE run_group_id = 'TEST-RUN-001';
```

## Performance Impact

- **Storage**: ~1MB per 1000 violations
- **Index Overhead**: ~30% additional storage
- **Query Performance**: Indexed queries <10ms typical
- **Migration Time**: <1 minute for typical database

## Notes

- Run during maintenance window if possible
- Monitor disk space during migration
- Indexes created for optimal query performance
- Triggers ensure data quality
- Consider partitioning for very large datasets
