from services.sabr import calibrate_surface
import logging, time

def run():
    logging.info("Calibration job start")
    calibrate_surface()
    logging.info("Calibration job end")