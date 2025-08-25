from services.basis import compute_basis_snapshot
import logging

def run():
    logging.info("Basis job start")
    compute_basis_snapshot()
    logging.info("Basis job end")