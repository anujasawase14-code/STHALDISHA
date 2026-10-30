from backend.gis.quality import validate_dataset_record


def test_missing_metadata_is_reported():
    problems = validate_dataset_record({})
    assert any("name" in item for item in problems)
    assert any("verification_status" in item for item in problems)


def test_unverified_dataset_cannot_be_treated_as_verified():
    record = {
        "name": "Example",
        "agency": "Example agency",
        "source_url": "https://example.org/data",
        "access_date": "2026-10-29",
        "coverage": "Example area",
        "crs": "EPSG:4326",
        "licence": "Check required",
        "verification_status": "source_listed_not_downloaded_or_reviewed",
    }
    problems = validate_dataset_record(record)
    assert any("not marked verified" in item for item in problems)


def test_readiness_endpoint_does_not_claim_safety():
    from fastapi.testclient import TestClient
    from backend.main import app

    response = TestClient(app).get("/api/assessment/readiness")
    assert response.status_code == 200
    payload = response.json()
    assert payload["is_safety_assessment"] is False
    assert payload["total_checks"] == 5
    assert payload["status"] == "INSUFFICIENT_EVIDENCE"


def test_assessment_summary_keeps_candidate_ranking_disabled():
    from fastapi.testclient import TestClient
    from backend.main import app

    payload = TestClient(app).get("/api/assessment/summary").json()
    assert payload["candidate_ranking"] is None
