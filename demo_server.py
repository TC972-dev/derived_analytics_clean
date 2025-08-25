"""Simple demo FastAPI server for testing."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Derived Analytics Demo", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def read_root():
    """Root endpoint for the API."""
    return {
        "message": "Welcome to Derived Analytics Demo API",
        "status": "running",
        "endpoints": [
            "/",
            "/api/health",
            "/api/alerts",
            "/api/demo"
        ]
    }

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "derived-analytics-api",
        "version": "1.0.0"
    }

@app.get("/api/alerts")
async def get_alerts():
    """Demo alerts endpoint."""
    return {
        "alerts": [
            {
                "id": 1,
                "timestamp": "2025-01-20T10:00:00Z",
                "severity": "high",
                "message": "Volatility spike detected in EUR/USD",
                "domain": "smile"
            },
            {
                "id": 2,
                "timestamp": "2025-01-20T09:45:00Z",
                "severity": "medium",
                "message": "Correlation change in G10 currencies",
                "domain": "correlation"
            },
            {
                "id": 3,
                "timestamp": "2025-01-20T09:30:00Z",
                "severity": "low",
                "message": "New calibration data available",
                "domain": "smile"
            }
        ],
        "total": 3
    }

@app.get("/api/demo")
async def demo_data():
    """Demo data endpoint."""
    return {
        "derivatives": [
            {
                "instrument": "EUR/USD Call",
                "strike": 1.0850,
                "expiry": "2025-03-21",
                "delta": 0.45,
                "gamma": 0.12,
                "vega": 0.08
            },
            {
                "instrument": "GBP/USD Put",
                "strike": 1.2650,
                "expiry": "2025-04-18",
                "delta": -0.32,
                "gamma": 0.09,
                "vega": 0.06
            }
        ],
        "risk_metrics": {
            "var_95": 125000,
            "expected_shortfall": 180000,
            "max_drawdown": 85000
        }
    }

if __name__ == "__main__":
    print("Starting Derived Analytics Demo Server...")
    print("Server will be available at: http://localhost:8000")
    print("API docs at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
