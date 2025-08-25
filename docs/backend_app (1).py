from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal, List, Optional
from core.config import settings
from services.compute import build_snapshot
from jobs.scheduler import start_scheduler
from services import basis as basis_svc
from core import db as core_db

Metric = Literal["atm", "skew", "curvature"]
Ccy = Literal["EUR", "GBP", "USD"]

app = FastAPI(title="Broker Vol Richness Workbench", version="0.2.0")

# CORS for dev (Vite)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Cell(BaseModel):
    expiry: str
    tenor: str
    value: float
    level: float
    change_dod: float
    confidence: Literal["high","medium","low"]
    stale: bool
    why: Optional[str] = None
    sources: Optional[int] = None
    last_update: Optional[str] = None

class Snapshot(BaseModel):
    as_of: str
    currency: Ccy
    metric: Metric
    unit: Literal["zscore"]
    expiries: List[str]
    tenors: List[str]
    cells: List[Cell]
    stats: Optional[dict] = None

class BasisRow(BaseModel):
    id: Optional[int] = None
    ts: str
    ccy: Ccy
    expiry: str
    tenor: str
    basis_type: Literal["event_premium","calendar_forward"]
    swaption_vol: float
    replicated_vol: Optional[float] = None
    basis_bp: float
    zscore: Optional[float] = None
    inputs_json: str
    quality_flag: Optional[str] = None

@app.get("/api/richness", response_model=Snapshot)
def richness(metric: Metric = Query(...), ccy: Ccy = Query(...)):
    if metric not in ("atm","skew","curvature"):
        raise HTTPException(status_code=400, detail="invalid metric")
    if ccy not in settings.CURRENCIES:
        raise HTTPException(status_code=400, detail="invalid ccy")
    return build_snapshot(metric=metric, ccy=ccy)

@app.get("/api/basis/event_premium", response_model=BasisRow)
def api_event_premium(
    ccy: Ccy = Query(...),
    expiry: str = Query(..., description="e.g., 1M,3M,6M,1Y"),
    tenor: str = Query(..., description="e.g., 10Y"),
    event_variance: float = Query(..., description="Event variance in nvol^2·years")
):
    row, err = basis_svc.compute_event_premium(ccy, expiry, tenor, event_variance)
    if err:
        raise HTTPException(status_code=400, detail=err)
    # Persist
    row_id = core_db.insert_basis_snapshot(**row)
    row["id"] = row_id
    return row

@app.get("/api/basis/calendar_forward", response_model=BasisRow)
def api_calendar_forward(
    ccy: Ccy = Query(...),
    tenor: str = Query(..., description="e.g., 10Y"),
    short: str = Query(..., description="short expiry, e.g., 3M"),
    long: str = Query(..., description="long expiry, e.g., 6M"),
    realized_fwd: Optional[float] = Query(None, description="Optional realized forecast for forward window (nvol)")
):
    row, err = basis_svc.compute_calendar_forward(ccy, short, long, tenor, realized_fwd)
    if err:
        raise HTTPException(status_code=400, detail=err)
    # Persist
    row_id = core_db.insert_basis_snapshot(**row)
    row["id"] = row_id
    return row

@app.get("/api/health")
def health():
    return {"status":"ok"}

@app.on_event("startup")
def on_startup():
    start_scheduler()