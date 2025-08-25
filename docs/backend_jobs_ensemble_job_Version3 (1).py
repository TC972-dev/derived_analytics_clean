# (If not already updated to reflect node publication logging)
import logging
from services.ensemble import blend_bucket
from core.config_extended import settings

def run():
    log=logging.getLogger("calibration")
    log.info("Ensemble blend (with node publication & divergence alerts) start")
    for ccy in settings.CURRENCIES:
        for expiry in settings.EXPIRIES:
            for tenor in settings.TENORS:
                try:
                    blend_bucket(ccy,expiry,tenor)
                except Exception as e:
                    log.exception("Ensemble blend failed %s %s %s: %s", ccy,expiry,tenor,e)
    log.info("Ensemble blend end")