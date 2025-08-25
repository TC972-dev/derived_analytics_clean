from services.ensemble import blend_bucket
from core.config_extended import settings

def test_blend_bucket():
    # Runs after some calibrations; ensure no crash
    blend_bucket(settings.CURRENCIES[0], settings.EXPIRIES[0], settings.TENORS[0])
    assert True