# Add inside start_scheduler()
    _scheduler.add_job(calendar_run, "interval", minutes=7, id="calendar_arb")