# Derived Analytics - Hedge Dashboard

A comprehensive financial derivatives analytics platform for smile calibration, correlation monitoring, and risk management.

## Quick Start

### Backend API
```bash
# Install dependencies
pip install -r requirements.txt

# Run the FastAPI server
python src/main.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

### Alerts API
The platform provides a unified alerts endpoint for monitoring system events:

- **`GET /api/alerts/recent`** - Retrieve recent alerts from both smile and correlation domains
  - Query parameters:
    - `domain` (optional): Filter by `smile` or `correlation`
    - `since_minutes` (optional): Minutes to look back (default: 1440, max: 10080)
  - Returns unified alert format with timestamp, severity, and domain-specific details
  - Performance: P95 latency < 100ms with 10k alerts

For detailed API documentation, see `docs/api-contract-addendum.md`.

## Documentation

- **PRD**: `docs/prd/index.md`
- **Architecture**: `docs/architecture/index.md`
- **API Contract**: `docs/api-contract-addendum.md`
- **User Stories**: `docs/stories/`

## Testing

```bash
# Unit tests
python tests/unit/test_alert_service.py

# Integration tests  
python tests/integration/test_alerts_endpoint.py

# Performance tests
python tests/performance/test_alerts_performance.py
```

## Project Structure

```
src/
├── api/           # FastAPI routes and models
├── services/      # Business logic and alert processing
├── persistence/   # Data access layer
└── main.py        # Application entry point

docs/              # Documentation and specifications
tests/             # Unit, integration, and performance tests
frontend/          # React TypeScript UI
```
