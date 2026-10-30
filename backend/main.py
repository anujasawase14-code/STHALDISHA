from pathlib import Path
from typing import Any
import json

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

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
        {"id": "source_provenance", "label": "Source provenance recorded", "status": "complete" if records else "pending"},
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
