import json
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/metadata/ratnagiri/official_source_audit.json"

SOURCES = [
    {
        "id": "maharashtra_sdma_landslide",
        "name": "Maharashtra SDMA Landslide Management Plan",
        "url": "https://sdma.maharashtra.gov.in/en/landslide-management-plan-of-maharashtra/",
        "agency": "Maharashtra State Disaster Management Authority",
        "data_type": "Landslide management / susceptibility source lead",
    },
    {
        "id": "gsi_bhusanket",
        "name": "GSI Bhusanket",
        "url": "https://bhusanket.gsi.gov.in/",
        "agency": "Geological Survey of India",
        "data_type": "Geological and landslide information source lead",
    },
    {
        "id": "bhuvan",
        "name": "ISRO Bhuvan",
        "url": "https://bhuvan.nrsc.gov.in/",
        "agency": "National Remote Sensing Centre, ISRO",
        "data_type": "Geospatial data and thematic mapping source lead",
    },
]

results = []

for source in SOURCES:
    item = dict(source)
    try:
        response = requests.get(
            source["url"],
            timeout=25,
            allow_redirects=True,
            headers={"User-Agent": "STHALDISHA-Research/1.0"},
        )
        item.update({
            "http_status": response.status_code,
            "reachable": response.ok,
            "final_url": response.url,
            "content_type": response.headers.get("Content-Type"),
            "content_length": len(response.content),
            "check_error": None,
        })
    except requests.RequestException as exc:
        item.update({
            "http_status": None,
            "reachable": False,
            "final_url": None,
            "content_type": None,
            "content_length": None,
            "check_error": str(exc),
        })

    item["verification_status"] = "source_reachable_not_data_verified" if item["reachable"] else "access_not_confirmed"
    results.append(item)

report = {
    "project": "STHALDISHA",
    "pilot": "Ratnagiri",
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "purpose": "Portal accessibility audit only; not GIS data validation.",
    "sources_checked": len(results),
    "results": results,
    "warning": (
        "A reachable website does not prove that downloadable, licensed, "
        "machine-readable GIS data exists or covers the Ratnagiri pilot area."
    ),
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")

print(json.dumps(report, indent=2))
print(f"\nAudit saved: {OUT}")
