# Calendar Storage Module

**Module**: calendar.store  
**Responsibility**: Persistence (flags, repairs)  
**Architecture Reference**: A1, A4

## Interface
```python
class CalendarStoreDAO:
    def persist_violations(self, violations: List[CalendarViolation], run_group_id: str) -> None
    def persist_repairs(self, repairs: List[CalendarRepair], run_group_id: str) -> None
    def get_violations(self, ccy: str, tenor: str, date_range: DateRange) -> List[CalendarViolation]
    def get_repairs(self, ccy: str, tenor: str, expiry: str) -> Optional[CalendarRepair]
    def cleanup_old_data(self, retention_days: int = 90) -> int
```

## Data Model

### calendar_arb_flags
Stores violation instances before repair (raw detection).
```sql
CREATE TABLE calendar_arb_flags (
  id INTEGER PRIMARY KEY,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  node_key TEXT NOT NULL,
  earlier_expiry TEXT NOT NULL,
  later_expiry TEXT NOT NULL,
  earlier_total_var REAL NOT NULL,
  later_total_var REAL NOT NULL,
  violation_tv REAL NOT NULL,
  violation_pct REAL NOT NULL,
  severity TEXT NOT NULL,
  detected_ts TEXT NOT NULL,
  repaired INTEGER NOT NULL DEFAULT 0,
  repair_id INTEGER,
  run_group_id TEXT NOT NULL,
  details_json TEXT
);
```

### calendar_arb_repair
Stores adjusted (repaired) node vols after isotonic smoothing.
```sql
CREATE TABLE calendar_arb_repair (
  id INTEGER PRIMARY KEY,
  ccy TEXT NOT NULL,
  tenor TEXT NOT NULL,
  node_key TEXT NOT NULL,
  expiry TEXT NOT NULL,
  raw_vol REAL NOT NULL,
  repaired_vol REAL NOT NULL,
  raw_total_var REAL NOT NULL,
  repaired_total_var REAL NOT NULL,
  adjustment_vol_bp REAL NOT NULL,
  adjustment_tv REAL NOT NULL,
  run_group_id TEXT NOT NULL,
  method TEXT NOT NULL,
  created_ts TEXT NOT NULL,
  factors_json TEXT
);
```

## Indexing Strategy
- **Primary Access**: (ccy, tenor, detected_ts) for violations
- **Repair Lookup**: (ccy, tenor, expiry) for snapshot building
- **Cleanup**: detected_ts, created_ts for retention

## Run Group ID
Format: `{ccy}-{tenor}-{detection_batch_ts}`  
Example: `EUR-10Y-20250820T103000Z`

All expiries for a currency-tenor processed together share this ID.

## Retention Policy
- **Default**: 90 days for both violations and repairs
- **Cleanup Job**: Daily purge of old data
- **Configurable**: CAL_ARB_RETENTION_DAYS

## Performance Considerations
- **Batch Inserts**: Use batch operations for large violation sets
- **Query Optimization**: Proper indexing for common access patterns
- **Connection Pooling**: Efficient database connection management

## Error Handling
- **Constraint Violations**: Unique constraints, foreign keys
- **Transaction Management**: Atomic operations for consistency
- **Retry Logic**: Handle transient database errors

## Monitoring
- **Storage Metrics**: Table sizes, growth rates
- **Query Performance**: Slow query monitoring
- **Retention Effectiveness**: Cleanup job statistics

## Testing
- **Unit**: DAO CRUD operations
- **Integration**: Full persistence pipeline
- **Performance**: Large dataset operations

## Traceability
- **Stories**: 2.2 (Persist Violations), 2.4 (Persist Repaired Vols)
- **Extension Design**: Section 4.1 (New Tables), Section 4.3 (Run Group ID)
