from services.calendar_arb import scan_calendar_monotonic
from core.config_extended import settings

def test_calendar_scan_runs():
    # Should not raise
    v = scan_calendar_monotonic(settings.CURRENCIES[0], settings.TENORS[0])
    assert isinstance(v, list)