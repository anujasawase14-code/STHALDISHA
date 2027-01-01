from pathlib import Path
from typing import Any

import geopandas as gpd
import rasterio

from rasterio.warp import transform_bounds
from rasterio.windows import Window
from shapely.geometry import box


VECTOR_EXTENSIONS = {".geojson", ".json", ".shp", ".gpkg"}
RASTER_EXTENSIONS = {".tif", ".tiff"}


def validate_geospatial_file(
    record: dict[str, Any],
    project_root: str | Path | None = None,
    expected_bounds: tuple[float, float, float, float] | None = None,
) -> dict[str, Any]:
    """
    Validate spatial file readability, CRS, geometry and optional coverage.

    expected_bounds must be WGS84:
    (min_longitude, min_latitude, max_longitude, max_latitude).

    Spatial validation does not establish scientific accuracy,
    source authenticity, licence compliance or hazard safety.
    """

    result = {
        "file": record.get("local_path"),
        "file_type": None,
        "readable": False,
        "crs": None,
        "crs_valid": False,
        "feature_count": None,
        "empty_geometries": None,
        "invalid_geometries": None,
        "coverage_check": "not_checked",
        "coverage_intersects": None,
        "spatial_validation_passed": False,
        "errors": [],
        "warnings": [],
    }

    path_value = record.get("local_path")

    if not path_value:
        result["errors"].append("Missing local_path.")
        return result

    path = Path(path_value)

    if not path.is_absolute() and project_root:
        path = Path(project_root) / path

    if not path.is_file():
        result["errors"].append(f"File does not exist: {path}")
        return result

    extension = path.suffix.lower()

    if extension in VECTOR_EXTENSIONS:
        result["file_type"] = "vector"

        try:
            gdf = gpd.read_file(path)
            result["readable"] = True
            result["feature_count"] = len(gdf)

            if gdf.empty:
                result["errors"].append("Vector dataset contains no features.")

            if gdf.crs is None:
                result["errors"].append("Vector dataset has no CRS.")
                return result

            result["crs"] = str(gdf.crs)
            result["crs_valid"] = True

            empty = gdf.geometry.isna() | gdf.geometry.is_empty
            result["empty_geometries"] = int(empty.sum())

            non_empty = gdf.loc[~empty]

            invalid = ~non_empty.geometry.is_valid
            result["invalid_geometries"] = int(invalid.sum())

            if result["empty_geometries"]:
                result["errors"].append("Empty geometries detected.")

            if result["invalid_geometries"]:
                result["errors"].append("Invalid geometries detected.")

            if expected_bounds is not None:
                if (
                    len(expected_bounds) != 4
                    or expected_bounds[0] >= expected_bounds[2]
                    or expected_bounds[1] >= expected_bounds[3]
                ):
                    result["errors"].append("Invalid expected_bounds.")
                else:
                    geographic = gdf.to_crs("EPSG:4326")
                    reference = box(*expected_bounds)

                    intersects = geographic.geometry.intersects(reference)
                    result["coverage_check"] = "bounding_box_intersection"
                    result["coverage_intersects"] = bool(intersects.any())

                    if not result["coverage_intersects"]:
                        result["errors"].append(
                            "Dataset does not intersect reference bounds."
                        )
            else:
                result["warnings"].append(
                    "Coverage not checked: Ratnagiri reference bounds unavailable."
                )

        except Exception as exc:
            result["errors"].append(
                f"Vector validation failed: {type(exc).__name__}: {exc}"
            )

    elif extension in RASTER_EXTENSIONS:
        result["file_type"] = "raster"

        try:
            with rasterio.open(path) as dataset:
                result["readable"] = True
                result["feature_count"] = dataset.count

                if dataset.width <= 0 or dataset.height <= 0:
                    result["errors"].append("Raster has invalid dimensions.")

                if dataset.crs is None:
                    result["errors"].append("Raster dataset has no CRS.")
                    return result

                result["crs"] = str(dataset.crs)
                result["crs_valid"] = True

                sample = dataset.read(
                    1,
                    window=Window(
                        0, 0,
                        min(dataset.width, 16),
                        min(dataset.height, 16),
                    ),
                )

                if sample.size == 0:
                    result["errors"].append("Raster contains no readable pixels.")

                if expected_bounds is not None:
                    if (
                        len(expected_bounds) != 4
                        or expected_bounds[0] >= expected_bounds[2]
                        or expected_bounds[1] >= expected_bounds[3]
                    ):
                        result["errors"].append("Invalid expected_bounds.")
                    else:
                        raster_bounds = transform_bounds(
                            dataset.crs,
                            "EPSG:4326",
                            *dataset.bounds,
                        )

                        raster_box = box(*raster_bounds)
                        reference = box(*expected_bounds)

                        intersects = raster_box.intersects(reference)

                        result["coverage_check"] = "bounding_box_intersection"
                        result["coverage_intersects"] = bool(intersects)

                        if not intersects:
                            result["errors"].append(
                                "Raster does not intersect reference bounds."
                            )
                else:
                    result["warnings"].append(
                        "Coverage not checked: Ratnagiri reference bounds unavailable."
                    )

        except Exception as exc:
            result["errors"].append(
                f"Raster validation failed: {type(exc).__name__}: {exc}"
            )

    else:
        result["errors"].append(
            f"Unsupported GIS file extension: {extension}"
        )

    result["spatial_validation_passed"] = len(result["errors"]) == 0

    return result
