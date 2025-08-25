# Core configuration for the broker vol analytics system
import os
from dataclasses import dataclass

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
class CompositeWeights:
    w_rmse: float
    w_arb: float
    w_jump: float
    w_cal: float   # calendar arbitrage penalty weight

@dataclass
class EnsembleConfig:
    method: str          # 'softmax' | 'inverse_rmse'
    softmax_temp: float
    dominance_cap: float
    min_weight: float
    disagreement_z_cap: float
    dispersion_conf_downgrade: float

@dataclass
class CalendarArbConfig:
    enabled: bool
    mode: str           # 'off' | 'flag' | 'repair' | 'shadow'
    eps: float          # Total variance tolerance
    warn_pct: float     # Warning threshold percentage
    severe_pct: float   # Severe threshold percentage
    repair_mode: str    # Repair mode
    adopt_repaired: bool # Use repaired vols in published metrics
    node_keys: list     # Node list for checks
    max_adj_bp: float   # Confidence degrade threshold
    w_calendar: float   # Calendar penalty weight in composite
    log_level: str      # Logging verbosity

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
    COMPOSITE: CompositeWeights
    ENSEMBLE: EnsembleConfig
    CALENDAR_ARB: CalendarArbConfig

# Environment-driven configuration
settings = Settings(
    EXPIRIES=["1M", "3M", "6M", "1Y"],
    TENORS=["2Y", "5Y", "10Y", "30Y"],
    CURRENCIES=["EUR", "GBP", "USD"],
    DB_PATH=os.getenv("DB_PATH", "demo_governance.db"),
    RNG_SEED=int(os.getenv("RNG_SEED", "42")),
    ROLLING_DAYS=int(os.getenv("ROLLING_DAYS", "21")),
    
    SABR=SabrConfig(
        beta_per_tenor={"2Y": 0.5, "5Y": 0.5, "10Y": 0.5, "30Y": 0.5},
        lambda_smooth=float(os.getenv("SABR_LAMBDA_SMOOTH", "0.1")),
        lambda_jump=float(os.getenv("SABR_LAMBDA_JUMP", "0.01")),
        recency_half_life_sec=int(os.getenv("SABR_RECENCY_HALF_LIFE", "3600")),
        wing_attenuation_gamma=float(os.getenv("SABR_WING_ATTENUATION", "0.5")),
        max_multi_start=int(os.getenv("SABR_MAX_MULTI_START", "5")),
        arb_grid_points=int(os.getenv("SABR_ARB_GRID_POINTS", "50")),
        arb_tolerance=float(os.getenv("SABR_ARB_TOLERANCE", "1e-6")),
        param_rho_bounds=(-0.99, 0.99),
        param_nu_bounds=(0.01, 2.0),
        min_alpha=float(os.getenv("SABR_MIN_ALPHA", "0.001"))
    ),
    
    BASIS=BasisConfig(
        rolling_days=int(os.getenv("BASIS_ROLLING_DAYS", "21")),
        z_info=float(os.getenv("BASIS_Z_INFO", "1.0")),
        z_warn=float(os.getenv("BASIS_Z_WARN", "2.0")),
        coverage_warn=float(os.getenv("BASIS_COVERAGE_WARN", "0.7")),
        coverage_invalid=float(os.getenv("BASIS_COVERAGE_INVALID", "0.5")),
        futures_min=int(os.getenv("BASIS_FUTURES_MIN", "3")),
        futures_max=int(os.getenv("BASIS_FUTURES_MAX", "10"))
    ),
    
    CMS=CmsConfig(
        window_days=int(os.getenv("CMS_WINDOW_DAYS", "30")),
        max_factors=int(os.getenv("CMS_MAX_FACTORS", "5")),
        r2_min=float(os.getenv("CMS_R2_MIN", "0.7")),
        resid_z_mild=float(os.getenv("CMS_RESID_Z_MILD", "1.5")),
        resid_z_strong=float(os.getenv("CMS_RESID_Z_STRONG", "2.5"))
    ),
    
    CONF=ConfidenceConfig(
        stale_seconds=int(os.getenv("CONF_STALE_SECONDS", "1800")),
        std_floor=float(os.getenv("CONF_STD_FLOOR", "0.5")),
        multi_source_min=int(os.getenv("CONF_MULTI_SOURCE_MIN", "2")),
        jump_warn=float(os.getenv("CONF_JUMP_WARN", "0.1")),
        jump_crit=float(os.getenv("CONF_JUMP_CRIT", "0.3")),
        rmse_warn=float(os.getenv("CONF_RMSE_WARN", "0.02")),
        rmse_crit=float(os.getenv("CONF_RMSE_CRIT", "0.05"))
    ),
    
    COMPOSITE=CompositeWeights(
        w_rmse=float(os.getenv("COMPOSITE_W_RMSE", "0.45")),
        w_arb=float(os.getenv("COMPOSITE_W_ARB", "0.25")),
        w_jump=float(os.getenv("COMPOSITE_W_JUMP", "0.20")),
        w_cal=float(os.getenv("COMPOSITE_W_CAL", "0.10"))  # Calendar penalty weight
    ),
    
    ENSEMBLE=EnsembleConfig(
        method=os.getenv("ENSEMBLE_METHOD", "softmax"),
        softmax_temp=float(os.getenv("ENSEMBLE_SOFTMAX_TEMP", "0.06")),
        dominance_cap=float(os.getenv("ENSEMBLE_DOMINANCE_CAP", "0.80")),
        min_weight=float(os.getenv("ENSEMBLE_MIN_WEIGHT", "0.20")),
        disagreement_z_cap=float(os.getenv("ENSEMBLE_DISAGREE_Z_CAP", "0.30")),
        dispersion_conf_downgrade=float(os.getenv("ENSEMBLE_DISPERSION_DOWNGRADE", "0.18"))
    ),
    
    CALENDAR_ARB=CalendarArbConfig(
        enabled=os.getenv("CAL_ARB_ENABLED", "true").lower() == "true",
        mode=os.getenv("CAL_ARB_MODE", "repair"),
        eps=float(os.getenv("CAL_ARB_EPS", "1e-5")),
        warn_pct=float(os.getenv("CAL_ARB_WARN_PCT", "0.005")),
        severe_pct=float(os.getenv("CAL_ARB_SEVERE_PCT", "0.015")),
        repair_mode=os.getenv("CAL_ARB_REPAIR_MODE", "repair"),
        adopt_repaired=os.getenv("CAL_ARB_ADOPT_REPAIRED", "false").lower() == "true",
        node_keys=["ATM", "25D", "25R", "10D", "10R"],
        max_adj_bp=float(os.getenv("CAL_ARB_MAX_ADJ_BP", "30")),
        w_calendar=float(os.getenv("CAL_ARB_W_CALENDAR", "0.10")),
        log_level=os.getenv("CAL_ARB_LOG_LEVEL", "info")
    )
)

# New environment driven thresholds for ensemble divergence
settings.ENSEMBLE_NODE_DELTAS = [0.10, 0.25, 0.50, 0.75, 0.90]

# Absolute normal vol divergence thresholds (in nvol points)
settings.ENSEMBLE_DIVERGENCE_THRESH_ATM = float(os.getenv("ENSEMBLE_DIVERGENCE_THRESH_ATM", "0.15"))
settings.ENSEMBLE_DIVERGENCE_THRESH_WING = float(os.getenv("ENSEMBLE_DIVERGENCE_THRESH_WING", "0.25"))
settings.ENSEMBLE_DIVERGENCE_ALERT_SEVERITY2 = float(os.getenv("ENSEMBLE_DIVERGENCE_ALERT_SEVERITY2", "0.35"))
settings.PUBLISH_ENSEMBLE_NODES = os.getenv("PUBLISH_ENSEMBLE_NODES", "true").lower() == "true"

# SSVI jump lambda
settings.SSVI_JUMP_LAMBDA = float(os.getenv("SSVI_JUMP_LAMBDA", "0.01"))
