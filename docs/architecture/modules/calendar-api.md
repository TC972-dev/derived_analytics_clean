# Calendar API Module

**Module**: calendar.api  
**Responsibility**: /api/calendar/violations endpoint handler  
**Architecture Reference**: A1

## Endpoint Specification

### GET /api/calendar/violations
Retrieve calendar arbitrage violations with filtering and pagination.

**Query Parameters**:
- `ccy` (required): Currency code
- `tenor` (optional): Tenor filter
- `severity` (optional): info|warn|severe
- `active_only` (default: true): Unrepaired violations only
- `limit` (default: 100, max: 1000): Page size
- `offset` (default: 0): Pagination offset

**Response Schema**:
```json
{
  "as_of": "2025-09-01T10:15:00Z",
  "currency": "EUR",
  "tenor": "10Y",
  "total_count": 15,
  "violations": [
    {
      "node": "ATM",
      "earlier_expiry": "3M",
      "later_expiry": "6M",
      "violation_tv": 0.00215,
      "violation_pct": 0.0072,
      "severity": "warn",
      "repaired": true,
      "adjustment_vol_bp": 5.4,
      "detected_ts": "2025-09-01T09:30:00Z",
      "run_group_id": "EUR-10Y-20250901T093000Z"
    }
  ]
}
```

## Implementation
```python
@router.get("/calendar/violations")
async def get_calendar_violations(
    ccy: str,
    tenor: Optional[str] = None,
    severity: Optional[ViolationSeverity] = None,
    active_only: bool = True,
    limit: int = Query(100, le=1000),
    offset: int = Query(0, ge=0),
    store: CalendarStoreDAO = Depends(get_calendar_store)
) -> CalendarViolationsResponse:
```

## Error Handling
- **400 Bad Request**: Invalid currency code, invalid severity
- **404 Not Found**: No violations found for criteria
- **500 Internal Server Error**: Database errors, system failures

## Performance Requirements
- **Response Time**: <200ms for typical queries
- **Throughput**: 100 req/sec sustained
- **Data Size**: Support up to 10K violations per response

## Security
- **Input Validation**: Sanitize all query parameters
- **Rate Limiting**: Prevent API abuse
- **Authentication**: Integrate with existing auth system

## Caching Strategy
- **Response Caching**: Cache by query signature for 5 minutes
- **Cache Invalidation**: Clear on new detection cycles
- **Memory Usage**: Limit cache size to prevent memory issues

## Monitoring
- **Request Metrics**: Count, latency, error rates
- **Query Performance**: Database query times
- **Cache Effectiveness**: Hit rates, invalidation frequency

## API Documentation
- **OpenAPI Schema**: Auto-generated from FastAPI
- **Examples**: Include sample requests/responses
- **Error Codes**: Document all possible error conditions

## Testing
- **Unit**: Handler logic with mock data
- **Integration**: Full API with database
- **Load**: Performance under concurrent requests

## Traceability
- **Stories**: 2.8 (Violations API Endpoint)
- **Extension Design**: Section 8.1 (GET /api/calendar/violations)
