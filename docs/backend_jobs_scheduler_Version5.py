@@
 from jobs.ensemble_job import run as ensemble_run
+from jobs.calendar_job import run as calendar_run  # ensure already imported earlier
@@ def start_scheduler():
     _scheduler.add_job(ensemble_run, "interval", minutes=5, id="ensemble")
+    # calendar job already configured; no change needed unless missing