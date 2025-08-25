import threading
import time
from typing import Optional

class Scheduler:
    def __init__(self):
        self.running = False
        self.thread: Optional[threading.Thread] = None
    
    def start(self):
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
    
    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join()
    
    def _run(self):
        while self.running:
            try:
                # Add background jobs here
                time.sleep(60)  # Check every minute
            except Exception as e:
                print(f"Scheduler error: {e}")
                time.sleep(60)

_scheduler = Scheduler()

def start_scheduler():
    _scheduler.start()

def stop_scheduler():
    _scheduler.stop()
