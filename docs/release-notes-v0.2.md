# STHALDISHA MVP v0.2 — release notes

## Improvements
- Responsive dashboard with clearer visual hierarchy and mobile layout.
- API-backed health, dataset count, verified hazard-layer count, and assessment status.
- Search and filter for registered source records.
- Five-gate evidence readiness checklist.
- `/api/assessment/readiness` endpoint with explicit `is_safety_assessment: false`.
- Automated tests for readiness status and disabled candidate ranking.

## Deliberate limitations
- The readiness checklist is an evidence-gap tracker, not an algorithmic hazard assessment.
- The map marker is only a provisional geographic orientation.
- No hazard polygons, composite risk score, or candidate relocation ranking are generated.
- The checklist's non-source gates remain pending until evidence is reviewed and documented; the UI does not let users mark them complete without an auditable workflow.

## Validation
- `python -m pytest -q`: 4 passed.
