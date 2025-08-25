from services.smile_calibrator import calibrate_surface_pair
from services.interpolate import generate_interpolated_nodes
from core.config_extended import settings
import logging

def run():
    log=logging.getLogger("calibration")
    log.info("Calibration job start (SABR + SSVI + interpolation)")
    calibrate_surface_pair()
    # Interpolate all buckets (could optimize by only new)
    for ccy in settings.CURRENCIES:
        for expiry in settings.EXPIRIES:
            for tenor in settings.TENORS:
                generate_interpolated_nodes(ccy,expiry,tenor)
    log.info("Calibration job end")