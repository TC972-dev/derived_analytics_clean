# (Append or modify existing Settings dataclass – only showing additions)

from dataclasses import dataclass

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

# ... inside settings = Settings(...)
settings.COMPOSITE = CompositeWeights(
    w_rmse=float(os.getenv("COMPOSITE_W_RMSE","0.5")),
    w_arb=float(os.getenv("COMPOSITE_W_ARB","0.25")),
    w_jump=float(os.getenv("COMPOSITE_W_JUMP","0.15")),
    w_cal=float(os.getenv("COMPOSITE_W_CAL","0.10"))
)

settings.ENSEMBLE = EnsembleConfig(
    method=os.getenv("ENSEMBLE_METHOD","softmax"),
    softmax_temp=float(os.getenv("ENSEMBLE_SOFTMAX_TEMP","0.05")),
    dominance_cap=float(os.getenv("ENSEMBLE_DOMINANCE_CAP","0.85")),
    min_weight=float(os.getenv("ENSEMBLE_MIN_WEIGHT","0.15")),
    disagreement_z_cap=float(os.getenv("ENSEMBLE_DISAGREE_Z_CAP","0.25")),
    dispersion_conf_downgrade=float(os.getenv("ENSEMBLE_DISPERSION_DOWNGRADE","0.15"))
)

# SSVI jump lambda
settings.SSVI_JUMP_LAMBDA = float(os.getenv("SSVI_JUMP_LAMBDA","0.01"))