import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

def csv_list(name: str, default: str):
    return [x.strip() for x in os.getenv(name, default).split(",") if x.strip()]

@dataclass
class SabrConfig:
    beta_per_tenor: dict         # tenor -> beta (float)
    lambda_smooth: float
    lambda_jump: float
    recency_half_life_sec: int
    wing_attenuation_gamma: float
    max_multi_start: int
    arb_grid_points: int
    arb_tolerance: float
    param_rho_bounds: tuple
    param_nu_bounds: tuple
    min_alpha: float

@dataclass
class BasisConfig:
    rolling_days: int
    z_info: float
    z_warn: float
    coverage_warn: float
    coverage_invalid: float
    futures_min: int
    futures_max: int

@dataclass
class CmsConfig:
    window_days: int
    max_factors: int
    r2_min: float
    resid_z_mild: float
    resid_z_strong: float

@dataclass
class ConfidenceConfig:
    stale_seconds: int
    std_floor: float
    multi_source_min: int
    jump_warn: float
    jump_crit: float
    rmse_warn: float
    rmse_crit: float

@dataclass
class Settings:
    EXPIRIES: list[str]
    TENORS: list[str]
    CURRENCIES: list[str]
    DB_PATH: str
    RNG_SEED: int
    ROLLING_DAYS: int
    SABR: SabrConfig
    BASIS: BasisConfig
    CMS: CmsConfig
    CONF: ConfidenceConfig

settings = Settings(
    EXPIRIES=csv_list("EXPIRIES", "1M,3M,6M,1Y"),
    TENORS=csv_list("TENORS", "2Y,5Y,10Y,30Y"),
    CURRENCIES=csv_list("CURRENCIES", "EUR,GBP,USD"),
    DB_PATH=os.getenv("DB_PATH","./data/workbench.sqlite"),
    RNG_SEED=int(os.getenv("RNG_SEED","12345")),
    ROLLING_DAYS=int(os.getenv("ROLLING_DAYS","21")),
    SABR=SabrConfig(
        beta_per_tenor={
            "2Y": float(os.getenv("SABR_BETA_2Y","0.0")),
            "5Y": float(os.getenv("SABR_BETA_5Y","0.0")),
            "10Y": float(os.getenv("SABR_BETA_10Y","0.0")),
            "30Y": float(os.getenv("SABR_BETA_30Y","0.0"))
        },
        lambda_smooth=float(os.getenv("SABR_LAMBDA_SMOOTH","0.05")),
        lambda_jump=float(os.getenv("SABR_LAMBDA_JUMP","0.02")),
        recency_half_life_sec=int(os.getenv("SABR_RECENCY_HALF_LIFE_SEC","7200")),
        wing_attenuation_gamma=float(os.getenv("SABR_WING_GAMMA","1.2")),
        max_multi_start=int(os.getenv("SABR_MULTI_START","4")),
        arb_grid_points=int(os.getenv("SABR_ARB_GRID_POINTS","31")),
        arb_tolerance=float(os.getenv("SABR_ARB_TOL","0.0005")),
        param_rho_bounds=(-0.9,0.9),
        param_nu_bounds=(0.05,2.0),
        min_alpha=1e-5
    ),
    BASIS=BasisConfig(
        rolling_days=int(os.getenv("BASIS_ROLLING_DAYS","21")),
        z_info=float(os.getenv("BASIS_Z_INFO","0.8")),
        z_warn=float(os.getenv("BASIS_Z_WARN","1.3")),
        coverage_warn=float(os.getenv("BASIS_COVERAGE_WARN","0.7")),
        coverage_invalid=float(os.getenv("BASIS_COVERAGE_INVALID","0.5")),
        futures_min=int(os.getenv("BASIS_FUTURES_MIN","2")),
        futures_max=int(os.getenv("BASIS_FUTURES_MAX","4"))
    ),
    CMS=CmsConfig(
        window_days=int(os.getenv("CMS_WINDOW_DAYS","30")),
        max_factors=int(os.getenv("CMS_MAX_FACTORS","5")),
        r2_min=float(os.getenv("CMS_R2_MIN","0.6")),
        resid_z_mild=float(os.getenv("CMS_RESID_Z_MILD","1.0")),
        resid_z_strong=float(os.getenv("CMS_RESID_Z_STRONG","1.5"))
    ),
    CONF=ConfidenceConfig(
        stale_seconds=int(os.getenv("CONF_STALE_SECONDS","1800")),
        std_floor=float(os.getenv("CONF_STD_FLOOR","0.0001")),
        multi_source_min=int(os.getenv("CONF_MULTI_SOURCE_MIN","2")),
        jump_warn=float(os.getenv("CONF_JUMP_WARN","0.10")),
        jump_crit=float(os.getenv("CONF_JUMP_CRIT","0.20")),
        rmse_warn=float(os.getenv("CONF_RMSE_WARN","0.50")),
        rmse_crit=float(os.getenv("CONF_RMSE_CRIT","0.80"))
    )
)