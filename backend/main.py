from pathlib import Path
from typing import Any
import json

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from backend.gis.spatial import validate_geospatial_file

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "data" / "metadata" / "dataset_registry.json"
FRONTEND_PATH = ROOT / "frontend" / "index.html"

app = FastAPI(
    title="STHALDISHA API",
    description="Explainable multi-hazard relocation decision-support prototype",
    version="0.2.0",
)

app.mount("/static", StaticFiles(directory=ROOT / "frontend"), name="static")


def load_registry() -> dict[str, Any]:
    if not REGISTRY_PATH.exists():
        return {"datasets": []}
    with REGISTRY_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return FRONTEND_PATH.read_text(encoding="utf-8")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "project": "STHALDISHA",
        "prototype_stage": "foundation",
        "hazard_analysis": "not_available_until_verified_data_is_added",
    }


@app.get("/api/datasets")
def datasets() -> dict[str, Any]:
    registry = load_registry()
    items = registry.get("datasets", [])
    return {
        "count": len(items),
        "datasets": items,
        "message": "Registry entries describe planned sources; availability and suitability must be verified.",
    }




@app.get("/api/datasets/spatial-validation")
def dataset_spatial_validation() -> dict[str, Any]:
    """Check technical GIS file properties; this is not scientific verification."""
    registry = load_registry()
    results = []

    for item in registry.get("datasets", []):
        local_path = item.get("local_path")

        if not local_path:
            results.append({
                "id": item.get("id"),
                "name": item.get("name"),
                "status": "not_downloaded",
                "spatial_validation": None,
            })
            continue

        validation = validate_geospatial_file(
            item,
            project_root=ROOT,
        )

        results.append({
            "id": item.get("id"),
            "name": item.get("name"),
            "status": (
                "passed"
                if validation["spatial_validation_passed"]
                else "failed"
            ),
            "spatial_validation": validation,
        })

    return {
        "count": len(results),
        "files_checked": sum(
            1 for item in results
            if item["spatial_validation"] is not None
        ),
        "not_downloaded": sum(
            1 for item in results
            if item["status"] == "not_downloaded"
        ),
        "results": results,
        "is_scientific_verification": False,
        "is_safety_assessment": False,
        "message": (
            "Technical GIS validation only. "
            "It does not establish scientific accuracy or location safety."
        ),
    }

@app.get("/api/assessment/summary")
def assessment_summary() -> dict[str, Any]:
    registry = load_registry()
    verified_hazards = [
        item for item in registry.get("datasets", [])
        if item.get("role") == "hazard"
        and item.get("verification_status") == "verified"
        and item.get("local_path")
    ]
    if not verified_hazards:
        return {
            "status": "INSUFFICIENT_EVIDENCE",
            "hazard_layers_available": 0,
            "message": (
                "No verified local hazard layers are registered. "
                "The prototype will not infer low hazard or safety from missing data."
            ),
            "candidate_ranking": None,
        }
    return {
        "status": "REVIEW_REQUIRED",
        "hazard_layers_available": len(verified_hazards),
        "message": "Verified hazard data is registered; spatial validation and documented decision rules are still required.",
        "candidate_ranking": None,
    }


@app.get("/api/assessment/readiness")
def assessment_readiness() -> dict[str, Any]:
    """Return transparent evidence gates; this is not a hazard or safety score."""
    registry = load_registry()
    records = registry.get("datasets", [])
    verified_hazards = [
        item for item in records
        if item.get("role") == "hazard"
        and item.get("verification_status") == "verified"
        and item.get("local_path")
        and Path(item["local_path"]).is_file()
    ]
    checks = [
        {"id": "source_provenance", "label": "Source inventory recorded", "status": "complete" if records else "pending"},
        {"id": "hazard_files", "label": "Machine-readable hazard files obtained", "status": "complete" if verified_hazards else "pending"},
        {"id": "licence", "label": "Licence and reuse rights checked", "status": "pending"},
        {"id": "spatial_metadata", "label": "Spatial metadata validated", "status": "pending"},
        {"id": "field_review", "label": "Field and community review completed", "status": "pending"},
    ]
    complete = sum(item["status"] == "complete" for item in checks)
    return {
        "status": "INSUFFICIENT_EVIDENCE" if not verified_hazards else "REVIEW_REQUIRED",
        "completed_checks": complete,
        "total_checks": len(checks),
        "checks": checks,
        "is_safety_assessment": False,
        "message": "Readiness checks track evidence gaps only. They do not establish that any location is safe or suitable for relocation.",
    }


@app.get("/api/ratnagiri/landslide-history")
def ratnagiri_landslide_history() -> dict[str, Any]:
    """Historical evidence extracted from Ratnagiri DDMP 2022-23."""
    source = ROOT / "data/interim/ratnagiri/landslide_ddmp_extract.json"

    if not source.exists():
        return {"status": "DATA_NOT_FOUND", "incidents": []}

    data = json.loads(source.read_text(encoding="utf-8"))
    return {
        "status": "HISTORICAL_EVIDENCE",
        "district": "Ratnagiri",
        "source": "District Disaster Management Plan 2022-23",
        "source_pages": data.get("source_pages", [34, 35, 36]),
        "verification_status": data.get(
            "verification_status",
            "document_extracted_not_independently_verified"
        ),
        "summary": data.get("summary", {}),
        "historical_incidents": data.get("historical_incidents", []),
        "limitations": data.get("limitations", []),
        "is_current_hazard_assessment": False,
        "is_relocation_safety_recommendation": False
    }
