"""Simplified main application for demo purposes."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Derived Analytics Dashboard", version="1.0.0")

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
        "message": "Derived Analytics Dashboard API",
        "status": "running",
        "version": "1.0.0",
        "endpoints": [
            "/",
            "/api/health",
            "/api/alerts/recent",
            "/api/correlation/matrix",
            "/api/richness",
            "/api/basis",
            "/api/calibration"
        ]
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "derived-analytics-api",
        "uptime": "running",
        "version": "1.0.0"
    }


@app.get("/api/alerts/recent")
async def get_recent_alerts():
    """Get recent alerts for dashboard."""
    return {
        "alerts": [
            {
                "id": 1,
                "timestamp": "2025-01-20T10:00:00Z",
                "severity": "high",
                "message": "Volatility spike detected in EUR/USD options",
                "domain": "smile",
                "details": {"pair": "EURUSD", "expiry": "1M", "change": "+15%"}
            },
            {
                "id": 2,
                "timestamp": "2025-01-20T09:45:00Z",
                "severity": "medium",
                "message": "Correlation breakdown in G10 currencies",
                "domain": "correlation",
                "details": {"pairs": ["EURUSD", "GBPUSD"], "correlation": 0.45}
            },
            {
                "id": 3,
                "timestamp": "2025-01-20T09:30:00Z",
                "severity": "low",
                "message": "New smile calibration completed",
                "domain": "smile",
                "details": {"buckets": 12, "success_rate": 0.98}
            }
        ],
        "total": 3,
        "last_updated": "2025-01-20T10:00:00Z"
    }


@app.get("/api/correlation/matrix")
async def get_correlation_matrix():
    """Get correlation matrix for dashboard."""
    return {
        "matrix": [
            [1.0, 0.85, 0.72, 0.65],
            [0.85, 1.0, 0.78, 0.69],
            [0.72, 0.78, 1.0, 0.82],
            [0.65, 0.69, 0.82, 1.0]
        ],
        "currencies": ["EUR", "GBP", "JPY", "CHF"],
        "as_of": "2025-01-20T10:00:00Z",
        "metric": "1M_ATM"
    }


@app.get("/api/richness")
async def get_richness_data():
    """Get richness data for dashboard."""
    return {
        "metrics": [
            {
                "bucket": "EURUSD_1M_5Y",
                "richness": 0.15,
                "rank": 1,
                "change_24h": 0.02
            },
            {
                "bucket": "GBPUSD_3M_10Y",
                "richness": 0.12,
                "rank": 2,
                "change_24h": -0.01
            },
            {
                "bucket": "USDJPY_1M_2Y",
                "richness": 0.08,
                "rank": 3,
                "change_24h": 0.005
            }
        ],
        "as_of": "2025-01-20T10:00:00Z"
    }


@app.get("/api/basis")
async def get_basis_data():
    """Get basis data for dashboard."""
    return {
        "snapshots": [
            {
                "currency": "EUR",
                "tenor": "5Y",
                "basis": 0.0025,
                "change_24h": 0.0003,
                "timestamp": "2025-01-20T10:00:00Z"
            },
            {
                "currency": "GBP",
                "tenor": "10Y",
                "basis": 0.0018,
                "change_24h": -0.0001,
                "timestamp": "2025-01-20T10:00:00Z"
            }
        ]
    }


@app.get("/api/calibration")
async def get_calibration_data():
    """Get calibration data for dashboard."""
    return {
        "champions": [
            {
                "bucket": "EURUSD_1M_5Y",
                "model": "SABR",
                "last_calibration": "2025-01-20T09:30:00Z",
                "success_rate": 0.98,
                "parameters": {"alpha": 0.15, "beta": 0.85, "rho": -0.25, "nu": 0.4}
            },
            {
                "bucket": "GBPUSD_3M_10Y",
                "model": "SSVI",
                "last_calibration": "2025-01-20T09:25:00Z",
                "success_rate": 0.96,
                "parameters": {"theta": 0.12, "phi": 1.2, "rho": -0.3}
            }
        ],
        "total_buckets": 45,
        "healthy_buckets": 43,
        "last_full_run": "2025-01-20T09:30:00Z"
    }

if __name__ == "__main__":
    print("Starting Derived Analytics Dashboard Server...")
    print("Server will be available at: http://localhost:8000")
    print("API docs at: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
