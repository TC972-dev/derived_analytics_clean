# Calendar KPI Module

**Module**: calendar.kpi  
**Responsibility**: Compute calendar KPI aggregates  
**Architecture Reference**: A2

## KPI Specifications

### calendar_violation_ratio
**Definition**: (# violating node pairs) / (total node pairs checked)  
**Range**: 0.0 - 1.0  
**Calculation**:
```sql
SELECT 
  COUNT(*) FILTER (WHERE violation_tv > 0) * 1.0 / 
  COUNT(DISTINCT (node_key, earlier_expiry, later_expiry))
FROM calendar_arb_flags 
WHERE DATE(detected_ts) = ?
```

### calendar_severe_count
**Definition**: Count of severity='severe' violations  
**Range**: Non-negative integer  
**Calculation**:
```sql
SELECT COUNT(*) 
FROM calendar_arb_flags 
WHERE DATE(detected_ts) = ? AND severity = 'severe'
```

### avg_calendar_adjustment_bp
**Definition**: Mean absolute vol adjustments (repaired only)  
**Range**: Non-negative real  
**Calculation**:
```sql
SELECT AVG(ABS(adjustment_vol_bp))
FROM calendar_arb_repair 
WHERE DATE(created_ts) = ?
```

### calendar_repair_coverage_pct
**Definition**: (repaired violations) / (total violations) × 100  
**Range**: 0.0 - 100.0  
**Calculation**:
```sql
SELECT 
  COUNT(*) FILTER (WHERE repaired = 1) * 100.0 / COUNT(*)
FROM calendar_arb_flags 
WHERE DATE(detected_ts) = ?
```

## Integration with KPI Daily Job

### Schema Extension
```json
{
  "kpi_daily": {
    "date": "2025-09-01",
    "metrics_json": {
      // ... existing metrics ...
      "calendar_violation_ratio": 0.05,
      "calendar_severe_count": 3,
      "avg_calendar_adjustment_bp": 8.67,
      "calendar_repair_coverage_pct": 75.0
    }
  }
}
```

### Validation Rules
```python
def validate_calendar_kpis(metrics: dict) -> list[str]:
    errors = []
    
    # Ratio validation
    if not (0.0 <= metrics.get('calendar_violation_ratio', 0) <= 1.0):
        errors.append("calendar_violation_ratio must be between 0 and 1")
    
    # Count validation  
    if metrics.get('calendar_severe_count', 0) < 0:
        errors.append("calendar_severe_count must be non-negative")
    
    # Adjustment validation
    if metrics.get('avg_calendar_adjustment_bp', 0) < 0:
        errors.append("avg_calendar_adjustment_bp must be non-negative")
    
    # Coverage validation
    if not (0.0 <= metrics.get('calendar_repair_coverage_pct', 0) <= 100.0):
        errors.append("calendar_repair_coverage_pct must be between 0 and 100")
    
    return errors
```

## Edge Case Handling

### No Violations
```python
# When no violations detected
calendar_violation_ratio = 0.0
calendar_severe_count = 0
avg_calendar_adjustment_bp = None  # or 0.0
calendar_repair_coverage_pct = None  # undefined
```

### No Repairs
```python
# When violations exist but no repairs performed
calendar_violation_ratio = actual_ratio
calendar_severe_count = actual_count  
avg_calendar_adjustment_bp = None  # no repairs to average
calendar_repair_coverage_pct = 0.0  # 0% coverage
```

## Performance Optimization
- **Query Caching**: Cache daily aggregations
- **Incremental Updates**: Only recompute when new data arrives
- **Index Usage**: Leverage date-based indexes for efficiency

## Quality Assurance
- **Data Consistency**: Cross-validate against source tables
- **Trend Analysis**: Monitor for unexpected changes
- **Alerting**: Alert on extreme values or missing data

## Historical Analysis
- **Trend Tracking**: Store daily KPIs for trend analysis
- **Seasonality**: Identify patterns by day of week, month
- **Correlation**: Analyze relationship with market events

## Testing
- **Unit**: KPI calculation with known data sets
- **Integration**: Full KPI job with calendar data
- **Validation**: Edge cases and error conditions

## Traceability
- **Stories**: 2.7 (Calendar KPI Additions)
- **Extension Design**: Section 10 (KPI Additions), Section 9 (Integration Points)
