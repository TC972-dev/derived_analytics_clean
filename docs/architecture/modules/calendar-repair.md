# Calendar Repair Module

**Module**: calendar.repair  
**Responsibility**: Apply isotonic upward repair  
**Architecture Reference**: A1, A2

## Interface
```python
def repair_isotonic_upward(
    violation_sequences: Dict[str, List[Tuple[str, float, float]]], 
    config: CalendarConfig
) -> Dict[str, List[CalendarRepair]]:
    """
    Apply isotonic regression to eliminate calendar violations.
    
    Args:
        violation_sequences: {node_key: [(expiry, T, w²)]} sorted by T
        config: Repair configuration (mode, limits)
    
    Returns:
        {node_key: [CalendarRepair]} with adjusted values
    """
```

## Algorithm: Pool Adjacent Violators (PAV)
1. **Input**: Sequence w²₁, w²₂, ..., w²ₙ sorted by expiry time T
2. **Upward-Only Constraint**: Never decrease any w²ᵢ
3. **Monotonic Enforcement**: If w²ⱼ < w²ᵢ for j > i, set w²ⱼ = w²ᵢ
4. **Iteration**: Repeat until sequence is non-decreasing
5. **Vol Conversion**: repaired_vol = √(w²'/T)

## Configuration
- **CAL_ARB_REPAIR_MODE**: off|flag|repair|shadow
- **MAX_CAL_ARB_ADJ_BP**: Maximum adjustment per node (default: 30bp)
- **CAL_ARB_MODE**: Controls repair execution

## Repair Modes
- **off**: No repair processing
- **flag**: Detect only, no repair computation
- **repair**: Compute and apply repairs to snapshots
- **shadow**: Compute repairs but don't adopt (evaluation)

## Constraints
- **Upward-Only**: Earlier maturities never adjusted downward
- **Adjustment Limits**: Cap adjustments at MAX_CAL_ARB_ADJ_BP
- **Minimal Change**: Use PAV algorithm for minimal adjustments

## Metrics
- **calendar_repair_adjustment_bp_sum**: Cumulative bp adjustments
- **calendar_repair_adjustments_active**: Active adjustments in latest cycle
- **calendar_repair_duration_ms**: Histogram of repair runtime

## Quality Assurance
- **Monotonicity**: Post-repair sequence guaranteed non-decreasing
- **Minimality**: PAV produces minimal upward adjustments
- **Limits**: Adjustments capped to prevent excessive distortion

## Error Handling
- Excessive adjustments: Cap at limit, log warning
- Invalid sequences: Skip repair, log error
- Empty inputs: Return empty repairs

## Performance
- **Complexity**: O(n) per node sequence
- **Target**: <5ms per node sequence
- **Memory**: In-place algorithm where possible

## Testing
- **Unit**: PAV algorithm on known sequences
- **Property**: Monotonic output, minimal adjustments
- **Integration**: Full detection→repair pipeline

## Traceability
- **Stories**: 2.3 (Isotonic Upward Repair)
- **Extension Design**: Section 5.5 (Repair Algorithm), Section 6.2 (Repair pseudocode)
