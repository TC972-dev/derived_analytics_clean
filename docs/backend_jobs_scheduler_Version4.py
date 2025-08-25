from jobs.ensemble_job import run as ensemble_run
# inside start_scheduler()
    _scheduler.add_job(ensemble_run, "interval", minutes=5, id="ensemble")