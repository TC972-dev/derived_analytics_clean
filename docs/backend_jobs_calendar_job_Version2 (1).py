import logging
from services.calendar_arb import scan_calendar_monotonic
from core.config_extended import settings

def run():
    log=logging.getLogger("calibration")
    log.info("Calendar arb scan start")
    for ccy in settings.CURRENCIES:
        for tenor in settings.TENORS:
            scan_calendar_monotonic(ccy,tenor)
    log.info("Calendar arb scan end")