import logging
from apscheduler.schedulers.background import BackgroundScheduler
from jobs.calibration_job import run as calib_run
from jobs.basis_job import run as basis_run
from jobs.cms_job import run as cms_run

_scheduler: BackgroundScheduler | None = None

def start_scheduler():
    global _scheduler
    if _scheduler:
        return
    _scheduler = BackgroundScheduler()
    # Calibration every 2 minutes (demo)
    _scheduler.add_job(calib_run, "interval", minutes=2, id="calibration")
    _scheduler.add_job(basis_run, "interval", minutes=3, id="basis")
    _scheduler.add_job(cms_run, "interval", minutes=5, id="cms")
    _scheduler.start()
    logging.info("Scheduler started with calibration/basis/cms jobs")