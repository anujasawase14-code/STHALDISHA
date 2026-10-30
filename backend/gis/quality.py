from pathlib import Path
from typing import Any


REQUIRED_METADATA = (
    "name",
    "agency",
    "source_url",
    "access_date",
    "coverage",
    "crs",
    "licence",
    "verification_status",
)


def validate_dataset_record(record: dict[str, Any]) -> list[str]:
    """Return metadata problems; this does not validate the geospatial file itself."""
    problems = []
    for key in REQUIRED_METADATA:
        if not record.get(key):
            problems.append(f"Missing required metadata: {key}")
    path_value = record.get("local_path")
    if path_value:
        if not Path(path_value).exists():
            problems.append(f"Local file does not exist: {path_value}")
    if record.get("verification_status") != "verified":
        problems.append("Dataset is not marked verified; do not use it for hazard scoring.")
    return problems
