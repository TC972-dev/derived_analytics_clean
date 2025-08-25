from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal, List
from core.config_extended import settings
from services.compute import build_snapshot
from services.basis import latest_basis
from services.cms import latest_cms
from services.sabr import latest_champion_params
from services.diagnostics import diagnostics_summary
from jobs.scheduler import start_scheduler
from logging_config import configure_logging

configure_logging()

Metric = Literal["atm","skew","curvature"]
Ccy = Literal["EUR","GBP","USD"]

app = FastAPI(title="Broker Vol Analytics Demo", version="0.3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
)

class Cell(BaseModel):
    expiry: str
    tenor: str
    value: float
    level: float
    change_dod: float
    confidence: Literal["high","medium","low"]
    stale: bool
    why: str | None = None
    sources: int | None = None
    last_update: str | None = None

class Snapshot(BaseModel):
    as_of: str
    currency: Ccy
    metric: Metric
    unit: Literal["zscore"]
    expiries: List[str]
    tenors: List[str]
    cells: List[Cell]

@app.get("/api/richness", response_model=Snapshot)
def richness(metric: Metric = Query(...), ccy: Ccy = Query(...)):
    if metric not in ("atm","skew","curvature"): raise HTTPException(400,"invalid metric")
    if ccy not in settings.CURRENCIES: raise HTTPException(400,"invalid ccy")
    return build_snapshot(metric=metric, ccy=ccy)

@app.get("/api/basis/latest")
def basis(ccy: Ccy, basis_type: Literal["swaption_capfloor","swaption_futures"]):
    rows = [r for r in latest_basis(ccy, limit=100) if r["basis_type"]==basis_type]
    return {"ccy":ccy,"basis_type":basis_type,"rows":rows}

@app.get("/api/cms/proxy")
def cms(ccy: Ccy="EUR", cms_tenor: str="10y-2y", expiry: str="3M"):
    rows = latest_cms(ccy, cms_tenor, expiry, limit=60)
    return {"ccy":ccy,"cms_tenor":cms_tenor,"expiry":expiry,"rows":rows}

@app.get("/api/smile/champion")
def smile_champion(ccy: Ccy, expiry: str, tenor: str):
    params=latest_champion_params(ccy,expiry,tenor)
    if not params: raise HTTPException(404,"not found")
    return {"ccy":ccy,"expiry":expiry,"tenor":tenor,"params":params[1]}

@app.get("/api/diagnostics")
def diagnostics():
    return diagnostics_summary()

@app.get("/api/health")
def health():
    return {"status":"ok"}

@app.on_event("startup")
def on_start():
    start_scheduler()