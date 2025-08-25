from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal, List, Optional
import json
from datetime import datetime, timezone

app = FastAPI(title="Broker Vol Richness Workbench", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class BasisRow(BaseModel):
    id: Optional[int] = None
    ts: str
    ccy: Literal["EUR", "GBP", "USD"]
    expiry: str
    tenor: str
    basis_type: Literal["event_premium", "calendar_forward"]
    swaption_vol: float
    replicated_vol: Optional[float] = None
    basis_bp: float
    zscore: Optional[float] = None
    inputs_json: str
    quality_flag: Optional[str] = None

# Mock data for testing
MOCK_VOL_DATA = {
    ("EUR", "1M", "10Y"): 50.0,
    ("EUR", "3M", "10Y"): 47.0,
    ("EUR", "6M", "10Y"): 44.0,
    ("EUR", "1Y", "10Y"): 42.0,
    ("GBP", "1M", "10Y"): 52.0,
    ("GBP", "3M", "10Y"): 49.0,
    ("GBP", "6M", "10Y"): 46.0,
    ("GBP", "1Y", "10Y"): 44.0,
    ("USD", "1M", "10Y"): 48.0,
    ("USD", "3M", "10Y"): 45.0,
    ("USD", "6M", "10Y"): 42.0,
    ("USD", "1Y", "10Y"): 40.0,
}

def get_mock_vol(ccy: str, expiry: str, tenor: str) -> float:
    """Get mock volatility data"""
    return MOCK_VOL_DATA.get((ccy, expiry, tenor), 45.0)

def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

@app.get("/api/basis/event_premium", response_model=BasisRow)
def api_event_premium(
    ccy: Literal["EUR", "GBP", "USD"] = Query(...),
    expiry: str = Query(..., description="e.g., 1M,3M,6M,1Y"),
    tenor: str = Query(..., description="e.g., 10Y"),
    event_variance: float = Query(..., description="Event variance in nvol^2·years")
):
    """Calculate event premium"""
    sigma_imp = get_mock_vol(ccy, expiry, tenor)
    
    # Simple calculation
    T = 1/12 if expiry.endswith("M") else float(expiry[:-1])
    var_imp = (sigma_imp ** 2) * T
    ev_var = max(0.0, float(event_variance))
    var_bg = var_imp - ev_var
    
    if var_bg <= 0:
        sigma_bg = 0.0
        quality = "invalid"
        basis_bp = sigma_imp
    else:
        sigma_bg = (var_bg / T) ** 0.5
        quality = "ok"
        basis_bp = sigma_imp - sigma_bg
    
    # Mock z-score
    z = 1.5 if basis_bp > 0 else -1.2
    
    inputs = {
        "expiry_years": T,
        "event_variance": ev_var,
        "var_imp": var_imp,
        "sigma_bg": sigma_bg
    }
    
    row = {
        "id": 1,
        "ts": now_iso(),
        "ccy": ccy,
        "expiry": expiry,
        "tenor": tenor,
        "basis_type": "event_premium",
        "swaption_vol": sigma_imp,
        "replicated_vol": sigma_bg,
        "basis_bp": basis_bp,
        "zscore": z,
        "inputs_json": json.dumps(inputs),
        "quality_flag": quality
    }
    return row

@app.get("/api/basis/calendar_forward", response_model=BasisRow)
def api_calendar_forward(
    ccy: Literal["EUR", "GBP", "USD"] = Query(...),
    tenor: str = Query(..., description="e.g., 10Y"),
    short: str = Query(..., description="short expiry, e.g., 3M"),
    long: str = Query(..., description="long expiry, e.g., 6M"),
    realized_fwd: Optional[float] = Query(None, description="Optional realized forecast for forward window (nvol)")
):
    """Calculate calendar forward"""
    sigma_S = get_mock_vol(ccy, short, tenor)
    sigma_L = get_mock_vol(ccy, long, tenor)
    
    # Simple calculation
    S = 1/12 if short.endswith("M") else float(short[:-1])
    L = 1/12 if long.endswith("M") else float(long[:-1])
    
    var_S = (sigma_S ** 2) * S
    var_L = (sigma_L ** 2) * L
    forward_var = (var_L - var_S) / (L - S)
    
    quality = "ok"
    if forward_var <= 0:
        sigma_fwd = 0.0
        quality = "invalid"
    else:
        sigma_fwd = forward_var ** 0.5
    
    if realized_fwd is not None:
        basis_bp = sigma_fwd - float(realized_fwd)
        z = 0.8 if basis_bp > 0 else -0.6
    else:
        basis_bp = 0.0
        z = None
    
    inputs = {
        "short_expiry": short,
        "long_expiry": long,
        "sigma_S": sigma_S,
        "sigma_L": sigma_L,
        "sigma_fwd": sigma_fwd,
        "realized_fwd": realized_fwd
    }
    
    row = {
        "id": 2,
        "ts": now_iso(),
        "ccy": ccy,
        "expiry": long,
        "tenor": tenor,
        "basis_type": "calendar_forward",
        "swaption_vol": sigma_L,
        "replicated_vol": sigma_fwd,
        "basis_bp": basis_bp,
        "zscore": z,
        "inputs_json": json.dumps(inputs),
        "quality_flag": quality
    }
    return row

@app.get("/api/health")
def health():
    return {"status": "ok", "message": "Simple backend is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
