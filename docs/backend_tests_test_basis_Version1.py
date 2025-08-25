from services.basis import compute_basis_snapshot, latest_basis
from core.config_extended import settings

def test_basis_generation():
    compute_basis_snapshot()
    rows = latest_basis(settings.CURRENCIES[0])
    assert isinstance(rows, list)