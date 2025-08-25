# Addendum: Advanced Analytics Demo Implementation

New Modules:
- SABR calibration (services/sabr.py)
- Basis analytics (services/basis.py)
- CMS proxy regression (services/cms.py)
- Extended config (core/config_extended.py)
- Jobs & scheduler for periodic runs
- Diagnostics & additional endpoints

Usage (after integrating):
1. Apply migration:
   python -m core.db_migration
2. Start backend:
   uvicorn app_extended:app --reload --port 8000
3. Wait for scheduled jobs (2–5 mins) or trigger manually:
   from services.sabr import calibrate_surface; calibrate_surface()
4. Query endpoints:
   /api/richness?metric=atm&ccy=EUR
   /api/basis/latest?ccy=EUR&basis_type=swaption_capfloor
   /api/cms/proxy
   /api/smile/champion?ccy=EUR&expiry=1M&tenor=5Y
   /api/diagnostics
5. Review methodology docs in docs/ directory.

Testing:
   pytest backend/tests (add pytest to requirements if desired).

Next Steps (Real Data):
- Implement real Hagan normal SABR.
- Introduce SSVI calibrator & champion scoring refinement.
- Replace mock generation with feed adapters.