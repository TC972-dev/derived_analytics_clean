# Calendar Metrics Module

**Module**: calendar.metrics  
**Responsibility**: Prometheus counters/histograms  
**Architecture Reference**: A8

## Metrics Specification

### Counters
```python
calendar_violations_total = Counter(
    'calendar_violations_total',
    'Total calendar arbitrage violations detected',
    ['ccy', 'tenor', 'severity']
)

calendar_severe_total = Counter(
    'calendar_severe_total', 
    'Count of severe calendar violations',
    ['ccy', 'tenor']
)

calendar_repair_adjustment_bp_sum = Counter(
    'calendar_repair_adjustment_bp_sum',
    'Cumulative basis point adjustments from repairs',
    ['ccy', 'tenor', 'node_key']
)
```

### Histograms
```python
calendar_detection_duration_ms = Histogram(
    'calendar_detection_duration_ms',
    'Calendar detection runtime in milliseconds',
    ['ccy', 'tenor'],
    buckets=[1, 5, 10, 25, 50, 100, 250, 500, 1000]
)

calendar_repair_duration_ms = Histogram(
    'calendar_repair_duration_ms',
    'Calendar repair runtime in milliseconds', 
    ['ccy', 'tenor'],
    buckets=[1, 2, 5, 10, 25, 50, 100]
)
```

### Gauges
```python
calendar_repair_adjustments_active = Gauge(
    'calendar_repair_adjustments_active',
    'Active adjustments in latest detection cycle',
    ['ccy', 'tenor']
)
```

## Instrumentation Points

### Detection Phase
```python
with calendar_detection_duration_ms.labels(ccy=ccy, tenor=tenor).time():
    violations = detect_calendar_violations(...)
    
for violation in violations:
    calendar_violations_total.labels(
        ccy=violation.ccy,
        tenor=violation.tenor, 
        severity=violation.severity
    ).inc()
    
    if violation.severity == 'severe':
        calendar_severe_total.labels(
            ccy=violation.ccy,
            tenor=violation.tenor
        ).inc()
```

### Repair Phase
```python
with calendar_repair_duration_ms.labels(ccy=ccy, tenor=tenor).time():
    repairs = repair_isotonic_upward(...)
    
for repair in repairs:
    calendar_repair_adjustment_bp_sum.labels(
        ccy=repair.ccy,
        tenor=repair.tenor,
        node_key=repair.node_key
    ).inc(repair.adjustment_vol_bp)
```

## Alerting Rules
```yaml
- alert: CalendarViolationsHigh
  expr: increase(calendar_violations_total[1h]) > 100
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "High calendar violation rate detected"

- alert: CalendarSevereViolations
  expr: increase(calendar_severe_total[15m]) > 5
  for: 0m
  labels:
    severity: critical
  annotations:
    summary: "Multiple severe calendar violations detected"

- alert: CalendarDetectionSlow
  expr: histogram_quantile(0.95, calendar_detection_duration_ms) > 100
  for: 10m
  labels:
    severity: warning
  annotations:
    summary: "Calendar detection performance degraded"
```

## Dashboards
### Calendar Overview Dashboard
- Total violations by severity (last 24h)
- Detection/repair performance trends
- Active adjustments by currency-tenor
- Violation rate by time of day

### Currency-Specific Dashboard
- Per-currency violation breakdown
- Node-level adjustment patterns
- Repair effectiveness over time
- Performance metrics by tenor

## Log Integration
```python
logger.info(
    "Calendar detection completed",
    extra={
        "event": "calendar_detection",
        "ccy": ccy,
        "tenor": tenor,
        "violations": len(violations),
        "severe": len([v for v in violations if v.severity == 'severe']),
        "duration_ms": detection_time,
        "run_group_id": run_group_id
    }
)
```

## Testing
- **Unit**: Metric collection with known inputs
- **Integration**: Full pipeline with metric verification
- **Load**: Metric performance under high throughput

## Traceability
- **Stories**: 2.1 (Detection metrics), 2.10 (Audit logging)
- **Extension Design**: Section 15 (Observability & Metrics)
