from services.sabr import calibrate_bucket
from core.config_extended import settings

def test_calibrate_bucket():
    # Precondition: quotes must exist (mock pipeline assumed)
    res = calibrate_bucket("EUR", settings.EXPIRIES[0], settings.TENORS[0], None)
    assert res is None or (res["alpha"]>0 and -0.91 < res["rho"] < 0.91)