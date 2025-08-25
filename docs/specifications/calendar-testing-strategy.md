# Calendar No‑Arbitrage Testing Strategy

## Test Categories

### Unit Tests

#### CAL-DET-01: Single Violation Detection
**Objective**: Verify detection of basic calendar violation  
**Setup**: Synthetic surface with 3M>6M ATM total variance violation  
**Input**: 
- EUR 10Y ATM vols: [45bp, 46bp, 40bp, 47bp] for [1M, 3M, 6M, 1Y]
- Total variances: [1.69e-06, 5.29e-06, 8.00e-06, 2.19e-05]
- Violation: 3M→6M (5.29e-06 > 8.00e-06, but 6M < 3M creates violation)

**Expected**: 1 violation detected with severity=warn, violation_pct ≈ 0.34%

#### CAL-DET-02: Multiple Node Violations
**Objective**: Test severity classification across multiple nodes  
**Setup**: Violations of varying magnitudes across node keys  
**Expected**: Correct severity counts (info, warn, severe)

#### CAL-ISO-01: Isotonic Repair Monotonic
**Objective**: Verify repair produces non-decreasing sequence  
**Input**: Violating w² sequence [1.69e-06, 5.29e-06, 3.82e-06, 2.19e-05]  
**Expected**: Repaired [1.69e-06, 5.29e-06, 5.29e-06, 2.19e-05]

#### CAL-ISO-02: No Change When Monotonic
**Objective**: Verify repair doesn't modify valid sequences  
**Input**: Already monotonic w² sequence  
**Expected**: Raw == Repaired (no adjustments)

### Integration Tests

#### CAL-CONF-01: Confidence Downgrade
**Objective**: Verify severe unrepaired violations lower confidence  
**Setup**: Severe violation persisting for 2+ cycles  
**Expected**: Confidence downgraded one level, factors include calendar component

#### CAL-PEN-01: Calendar Penalty Scoring
**Objective**: Test calendar_penalty influence on composite  
**Setup**: w_calendar=0.1, violations with penalty=2.5  
**Expected**: Composite increases by 0.25

#### CAL-KPI-01: KPI Integration
**Objective**: Verify KPI computation after detection/repair  
**Setup**: Known violation/repair counts  
**Expected**: KPI fields present with correct values in metrics_json

#### CAL-SHAD-01: Shadow Mode
**Objective**: Verify shadow mode computes but doesn't adopt repairs  
**Setup**: CAL_ARB_MODE=shadow  
**Expected**: Repairs computed and stored, but snapshot levels unchanged

#### CAL-ADOPT-01: Repair Adoption
**Objective**: Test snapshot adoption of repaired values  
**Setup**: CAL_ARB_MODE=repair, CAL_ARB_ADOPT_REPAIRED=true  
**Expected**: Snapshot level equals repaired_vol

### API Tests

#### CAL-API-01: Violations Endpoint
**Objective**: Test /api/calendar/violations endpoint  
**Setup**: Persisted violations with various filters  
**Expected**: 200 response, JSON schema valid, filtering works

**Test Cases**:
```python
def test_violations_api():
    # Basic query
    response = client.get("/api/calendar/violations?ccy=EUR")
    assert response.status_code == 200
    assert "violations" in response.json()
    
    # Filtering
    response = client.get("/api/calendar/violations?ccy=EUR&severity=severe")
    violations = response.json()["violations"]
    assert all(v["severity"] == "severe" for v in violations)
    
    # Pagination
    response = client.get("/api/calendar/violations?ccy=EUR&limit=5&offset=10")
    assert len(response.json()["violations"]) <= 5
```

### Performance Tests

#### CAL-PERF-01: Detection Performance
**Objective**: Verify detection meets performance targets  
**Setup**: Realistic data volumes (4 expiries × 5 nodes × 10 currencies)  
**Expected**: <25ms per currency-tenor group

**Benchmark**:
```python
def test_detection_performance():
    start_time = time.time()
    violations = detect_calendar_violations(test_data)
    duration = (time.time() - start_time) * 1000
    assert duration < 25  # milliseconds
```

### Property Tests

#### Property: Repair Monotonicity
**Property**: Repair never decreases any total variance  
**Generator**: Random w² sequences with violations  
**Invariant**: ∀i, repaired_w²[i] ≥ raw_w²[i]

#### Property: Minimal Adjustments
**Property**: PAV produces minimal upward adjustments  
**Generator**: Violating sequences  
**Invariant**: Sum of adjustments ≤ any other monotonic repair

### Acceptance Tests (Gherkin)

```gherkin
Feature: Calendar Violation Detection
  Scenario: Detect severe violation
    Given EUR 10Y champion nodes with ATM vols [45bp, 46bp, 30bp, 47bp]
    When calendar detection runs
    Then violation detected between 3M and 6M
    And severity is "severe"
    And violation_pct is approximately 0.43

  Scenario: No violations in monotonic sequence  
    Given EUR 10Y champion nodes with monotonic total variance
    When calendar detection runs
    Then no violations are recorded
    
Feature: Calendar Repair
  Scenario: Isotonic repair eliminates violations
    Given violating total variance sequence
    When isotonic repair runs
    Then repaired sequence is non-decreasing
    And adjustments are minimal
```

### Load Tests

#### Concurrent API Requests
**Objective**: Test API under concurrent load  
**Setup**: 100 concurrent requests to violations endpoint  
**Expected**: <200ms P95 latency, no errors

#### Large Dataset Processing
**Objective**: Test detection with large violation sets  
**Setup**: 1000+ violations across multiple currencies  
**Expected**: Processing completes within timeout

### Security Tests

#### Input Validation
**Objective**: Test API parameter validation  
**Test Cases**:
- Invalid currency codes
- SQL injection attempts
- Excessive limit values
- Negative offsets

#### Data Integrity
**Objective**: Verify audit hash detects tampering  
**Setup**: Modify repaired data after hash computation  
**Expected**: Hash verification fails

### Test Data Management

#### Synthetic Data Generation
```python
def generate_violating_surface(
    expiries: List[str],
    violation_nodes: List[str],
    violation_magnitude: float
) -> Dict[str, Dict[str, float]]:
    """Generate test surface with known violations"""
```

#### Test Database Setup
```sql
-- Test data cleanup
DELETE FROM calendar_arb_flags WHERE run_group_id LIKE 'TEST-%';
DELETE FROM calendar_arb_repair WHERE run_group_id LIKE 'TEST-%';

-- Test data insertion
INSERT INTO calendar_arb_flags (...) VALUES (...);
```

### Continuous Integration

#### Test Pipeline
1. **Unit Tests**: Fast feedback on core logic
2. **Integration Tests**: Database and API functionality  
3. **Performance Tests**: Regression detection
4. **Property Tests**: Invariant validation

#### Test Coverage Requirements
- **Unit Tests**: >90% line coverage
- **Integration Tests**: All API endpoints, database operations
- **Property Tests**: Core algorithms (detection, repair)

#### Test Environment
- **Database**: In-memory SQLite for speed
- **Mocking**: External dependencies (champion data)
- **Fixtures**: Reusable test data sets

### Manual Testing Scenarios

#### End-to-End Workflow
1. Enable calendar detection (CAL_ARB_ENABLED=true)
2. Run calibration pipeline
3. Verify violations detected and persisted
4. Enable repair (CAL_ARB_MODE=repair)
5. Verify repairs computed and stored
6. Enable adoption (CAL_ARB_ADOPT_REPAIRED=true)
7. Verify snapshots reflect repaired values

#### Configuration Testing
- Test all flag combinations
- Verify invalid configurations rejected
- Test hot reload behavior (if supported)

#### Rollback Testing
- Disable features in reverse order
- Verify system returns to baseline behavior
- Test data cleanup procedures

### Test Automation

#### Pytest Configuration
```python
# conftest.py
@pytest.fixture
def calendar_test_db():
    """Provide clean test database"""
    
@pytest.fixture  
def sample_violations():
    """Provide sample violation data"""
```

#### Test Execution
```bash
# Run all calendar tests
pytest tests/calendar/ -v

# Run specific test categories
pytest -m "calendar and unit"
pytest -m "calendar and integration"
pytest -m "calendar and performance"

# Generate coverage report
pytest --cov=src/calendar --cov-report=html
```

This comprehensive testing strategy ensures calendar no‑arbitrage functionality is thoroughly validated before production deployment.
