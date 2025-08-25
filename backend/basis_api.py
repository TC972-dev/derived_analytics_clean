"""
FastAPI endpoints for basis analysis
Provides endpoints for event_premium and calendar_forward calculations
"""

from fastapi import FastAPI, HTTPException, Query
from typing import Dict, Any, Optional
from pydantic import BaseModel
from services.basis import (
    calculate_event_premium,
    calculate_calendar_forward,
    get_basis_analysis_summary,
    run_basis_analysis_job
)
from core.db_basis import get_basis_snapshots, get_basis_summary_by_type

app = FastAPI(title="Basis Analysis API", version="1.0.0")


# Pydantic models for request/response
class EventPremiumRequest(BaseModel):
    sigma_implied: float
    time_horizon: float
    event_variance: float
    ccy: str = "EUR"
    window_days: int = 60


class CalendarForwardRequest(BaseModel):
    sigma_short: float
    sigma_long: float
    expiry_short: float
    expiry_long: float
    realized_forward: float
    ccy: str = "EUR"
    window_days: int = 60


class BasisAnalysisResponse(BaseModel):
    status: str
    message: str
    data: Dict[str, Any]
    record_id: Optional[int] = None


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Basis Analysis API",
        "version": "1.0.0",
        "endpoints": [
            "/api/basis/event_premium",
            "/api/basis/calendar_forward",
            "/api/basis/summary/{ccy}",
            "/api/basis/snapshots",
            "/api/basis/run_job/{ccy}"
        ]
    }


@app.post("/api/basis/event_premium", response_model=BasisAnalysisResponse)
async def compute_event_premium(request: EventPremiumRequest):
    """
    Compute event premium analysis
    
    Separates policy/event variance from background volatility using:
    σ_imp²·T = σ_bg²·T + Σ V_event,i
    """
    try:
        result = calculate_event_premium(
            sigma_implied=request.sigma_implied,
            time_horizon=request.time_horizon,
            event_variance=request.event_variance,
            ccy=request.ccy,
            window_days=request.window_days
        )
        
        return BasisAnalysisResponse(
            status="success",
            message=f"Event premium calculated for {request.ccy}",
            data=result,
            record_id=result["record_id"]
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calculation failed: {str(e)}")


@app.post("/api/basis/calendar_forward", response_model=BasisAnalysisResponse)
async def compute_calendar_forward(request: CalendarForwardRequest):
    """
    Compute calendar forward analysis
    
    Calculates forward vol between two expiries using variance additivity:
    σ_fwd = sqrt((var_L − var_S)/(L − S))
    """
    try:
        result = calculate_calendar_forward(
            sigma_short=request.sigma_short,
            sigma_long=request.sigma_long,
            expiry_short=request.expiry_short,
            expiry_long=request.expiry_long,
            realized_forward=request.realized_forward,
            ccy=request.ccy,
            window_days=request.window_days
        )
        
        return BasisAnalysisResponse(
            status="success",
            message=f"Calendar forward calculated for {request.ccy}",
            data=result,
            record_id=result["record_id"]
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calculation failed: {str(e)}")


@app.get("/api/basis/summary/{ccy}")
async def get_basis_summary(ccy: str):
    """
    Get basis analysis summary for a currency
    """
    try:
        summary = get_basis_analysis_summary(ccy)
        return {
            "status": "success",
            "currency": ccy,
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get summary: {str(e)}")


@app.get("/api/basis/snapshots")
async def get_basis_snapshots(
    ccy: Optional[str] = Query(None, description="Filter by currency"),
    basis_type: Optional[str] = Query(None, description="Filter by basis type"),
    limit: int = Query(100, description="Maximum number of records"),
    days_back: int = Query(30, description="Number of days back to look")
):
    """
    Get basis snapshots with optional filtering
    """
    try:
        snapshots = get_basis_snapshots(
            ccy=ccy,
            basis_type=basis_type,
            limit=limit,
            days_back=days_back
        )
        
        return {
            "status": "success",
            "count": len(snapshots),
            "filters": {
                "ccy": ccy,
                "basis_type": basis_type,
                "limit": limit,
                "days_back": days_back
            },
            "snapshots": snapshots
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get snapshots: {str(e)}")


@app.get("/api/basis/summary_by_type")
async def get_basis_summary_by_type():
    """
    Get summary statistics by basis type and currency
    """
    try:
        summary = get_basis_summary_by_type()
        return {
            "status": "success",
            "summary": summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get summary by type: {str(e)}")


@app.post("/api/basis/run_job/{ccy}")
async def run_basis_job(ccy: str):
    """
    Run complete basis analysis job for a currency
    """
    try:
        results = run_basis_analysis_job(ccy)
        return {
            "status": "success",
            "currency": ccy,
            "job_results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Job failed: {str(e)}")


@app.get("/api/basis/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "basis_analysis",
        "timestamp": "2025-08-21T12:00:00Z"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
