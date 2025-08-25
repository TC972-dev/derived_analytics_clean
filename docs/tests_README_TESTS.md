# Test Suite Overview

Included test scaffolds for Calendar No-Arbitrage extension:

- test_calendar_detection.py
  Validates basic violation detection on a synthetic monotonically-broken sequence.

- test_calendar_repair.py
  Ensures upward-only isotonic repair enforces non-decreasing total variance and does not alter leading point.

- test_snapshot_calendar_adoption.py
  Confirms snapshot builder applies repaired vol adjustments (+bp) to displayed level when
  feature flags (CAL_ARB_ENABLED, CAL_ARB_MODE=repair, CAL_ARB_ADOPT_REPAIRED) are active.

How to run: