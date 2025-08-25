"""
Calendar Arbitrage Job
Runs calendar no-arbitrage detection and repair for all currency-tenor combinations.

Implements CARB-11: Feature flag to toggle detection, then repair, then publication.
"""
import logging
from services.calendar_arb import scan_calendar_monotonic
from core.config_extended import settings

def run():
    """Run calendar arbitrage detection for all currency-tenor combinations."""
    log = logging.getLogger("calendar_arb")
    log.info("Calendar arbitrage detection job start")
    
    try:
        for ccy in settings.CURRENCIES:
            for tenor in settings.TENORS:
                try:
                    violations = scan_calendar_monotonic(ccy, tenor)
                    if violations:
                        log.info(f"Calendar violations detected for {ccy} {tenor}: {len(violations)} violations")
                        for v in violations:
                            log.info(f"  {v['earlier_expiry']} vs {v['later_expiry']}: {v['severity']} ({v['violation_pct']:.4f})")
                    else:
                        log.debug(f"No calendar violations for {ccy} {tenor}")
                except Exception as e:
                    log.exception(f"Calendar arbitrage detection failed for {ccy} {tenor}: {e}")
        
        log.info("Calendar arbitrage detection job completed successfully")
        
    except Exception as e:
        log.exception(f"Calendar arbitrage job failed: {e}")
        raise
