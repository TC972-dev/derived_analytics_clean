import logging
from services.ensemble import blend_bucket
from core.config_extended import settings

def run():
    log=logging.getLogger("calibration")
    log.info("Ensemble blend start")
    for ccy in settings.CURRENCIES:
        for expiry in settings.EXPIRIES:
            for tenor in settings.TENORS:
                blend_bucket(ccy,expiry,tenor)
    log.info("Ensemble blend end")