# Calendar Detection Module

**Module**: calendar.detect  
**Responsibility**: Build total variance sequences, detect violations  
**Architecture Reference**: A1, A2

## Interface
```python
def detect_calendar_violations(
    ccy: str, 
    tenor: str, 
    champion_nodes: Dict[str, Dict[str, float]], 
    config: CalendarConfig
) -> List[CalendarViolation]:
    """
    Detect calendar arbitrage violations across expiries.
    
    Args:
        ccy: Currency code (EUR, USD, etc.)
        tenor: Tenor string (10Y, 5Y, etc.)
        champion_nodes: {expiry: {node_key: vol}} nested dict
        config: Detection configuration (epsilon, thresholds)
    
    Returns:
        List of CalendarViolation objects with severity classification
    """
```

## Algorithm
1. **Total Variance Calculation**: w² = σ² × T for each (expiry, node_key)
2. **Monotonicity Check**: For each node_key, verify w²(T₂) ≥ w²(T₁) - ε where T₂ > T₁
3. **Violation Recording**: If w²(T₂) < w²(T₁) - ε, record violation with severity
4. **Severity Classification**: 
   - info: <0.5% of earlier total variance
   - warn: 0.5-1.5%
   - severe: ≥1.5%

## Configuration
- **CAL_ARB_ENABLED**: Master enable flag
- **CAL_ARB_EPS**: Tolerance threshold (default: 1e-5)
- **CAL_ARB_WARN_PCT**: Warning threshold (default: 0.005)
- **CAL_ARB_SEVERE_PCT**: Severe threshold (default: 0.015)
- **CAL_ARB_NODE_KEYS**: Node list for detection (default: ATM,25P,25R,10P,10R)

## Metrics
- **calendar_violations_total**: Counter of total violations detected
- **calendar_severe_total**: Counter of severe violations
- **calendar_detection_duration_ms**: Histogram of detection runtime

## Error Handling
- Missing node data: Skip that node_key entirely, log warning
- Invalid volatility: Filter negative/zero vols, log error
- Empty expiry set: Return empty violations list

## Performance
- **Complexity**: O(n×k) where n=expiries, k=nodes
- **Target**: <25ms per currency-tenor group
- **Optimization**: Adjacent pair checks only (monotonicity property)

## Testing
- **Unit**: Synthetic sequences with known violations
- **Property**: Detection finds all violations, no false negatives
- **Performance**: Benchmark against realistic data sizes

## Traceability
- **Stories**: 2.1 (Calendar Violations Detection)
- **Extension Design**: Section 5.3 (Violation Detection), Section 6.1 (Detection pseudocode)
