# API Contract: Basis (event_premium and calendar_forward)

## GET /api/basis/event_premium
Query params:
- ccy: "EUR" | "GBP" | "USD" (required)
- expiry: e.g., "1M","3M","6M","1Y" (required)
- tenor: e.g., "10Y" (required)
- event_variance: number (required), units nvol^2·years

Response (200):
```json
{
  "id": 123,
  "ts": "2025-08-24T04:31:00Z",
  "ccy": "EUR",
  "expiry": "1M",
  "tenor": "10Y",
  "basis_type": "event_premium",
  "swaption_vol": 50.0,
  "replicated_vol": 44.9,
  "basis_bp": 5.1,
  "zscore": 1.7,
  "inputs_json": "{\"expiry_years\":0.0833,\"event_variance\":40.0,\"var_imp\":208.3,\"sigma_bg\":44.9}",
  "quality_flag": "ok"
}
```

Notes:
- swaption_vol is current ATM nvol from metric_history.
- replicated_vol is background vol after removing event variance.
- basis_bp is σ_imp − σ_bg (nvol).
- zscore is computed from rolling history of this basis bucket if enough history exists; else null.

## GET /api/basis/calendar_forward
Query params:
- ccy: "EUR" | "GBP" | "USD" (required)
- tenor: e.g., "10Y" (required)
- short: short expiry, e.g., "3M" (required)
- long: long expiry, e.g., "6M" (required)
- realized_fwd: number (optional), forward-window realized forecast (nvol)

Response (200):
```json
{
  "id": 124,
  "ts": "2025-08-24T04:31:12Z",
  "ccy": "EUR",
  "expiry": "6M",
  "tenor": "10Y",
  "basis_type": "calendar_forward",
  "swaption_vol": 44.0,
  "replicated_vol": 40.8,
  "basis_bp": 2.3,
  "zscore": 1.9,
  "inputs_json": "{\"short_expiry\":\"3M\",\"long_expiry\":\"6M\",\"sigma_S\":47.0,\"sigma_L\":44.0,\"sigma_fwd\":40.8,\"realized_fwd\":38.5}",
  "quality_flag": "ok"
}
```

Notes:
- replicated_vol is the implied forward vol between short and long expiries.
- If `realized_fwd` is omitted, basis_bp=0 and zscore=null (pure extraction + hedge ratio available from inputs).