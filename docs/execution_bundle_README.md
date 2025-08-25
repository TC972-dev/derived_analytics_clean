# Execution Bundle (PRD v0.4 + Architecture v0.1 Overview)

This bundle aggregates the essential documents to implement Phase 1:
- PRD: docs/prd/index.md
- Architecture: docs/architecture/index.md
- Migration: 20250815_phase1_init.sql
- KPI Schema: kpi_daily_json_schema.md
- SABR vs SSVI Guidance: sabr_ssvi_operational_guidance.md
- Gherkin Scenarios: gherkin_acceptance_scenarios_phase1.md

Import Order for New Engineers:
1. Read PRD Sections 1–3 (business & data model)
2. Read Architecture Sections 1–4 (flows & pipeline)
3. Review SABR vs SSVI guidance (operational)
4. Inspect migration SQL & run locally
5. Execute Gherkin scenarios mentally / map to tests
6. Implement or verify KPI schema and daily job

Coverage Matrix:
| Artifact | Business | Data | API | Models | Governance | Ops | Test |
|----------|----------|------|-----|--------|------------|-----|------|
| PRD | ✓ | ✓ | ✓ | ✓ (summary) | ✓ | ✓ (NFR) | ✓ (plan) |
| Architecture | ✓ | ✓ | ✓ | ✓ (detail) | ✓ | ✓ | ✓ |
| SABR vs SSVI | Partial | N/A | N/A | ✓ | ✓ | N/A | Support |
| KPI Schema | N/A | ✓ | ✓ | N/A | N/A | N/A | ✓ |
| Gherkin | ✓ | Partial | ✓ | ✓ | ✓ | N/A | ✓ |

(End)