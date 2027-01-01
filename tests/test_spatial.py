import geopandas as gpd
import numpy as np
import rasterio

from rasterio.transform import from_origin
from shapely.geometry import Point

from backend.gis.spatial import validate_geospatial_file


def test_valid_geojson(tmp_path):
    path = tmp_path / "valid.geojson"

    gdf = gpd.GeoDataFrame(
        {"name": ["Ratnagiri test"]},
        geometry=[Point(73.30, 16.99)],
        crs="EPSG:4326",
    )
    gdf.to_file(path, driver="GeoJSON")

    result = validate_geospatial_file({"local_path": str(path)})

    assert result["readable"] is True
    assert result["crs_valid"] is True
    assert result["feature_count"] == 1
    assert result["spatial_validation_passed"] is True


def test_missing_crs_is_rejected(tmp_path):
    path = tmp_path / "no_crs.shp"
    gdf = gpd.GeoDataFrame(
        {"name": ["Test"]},
        geometry=[Point(73.30, 16.99)],
    )
    gdf.to_file(path, driver="ESRI Shapefile", index=False)

    prj_file = path.with_suffix(".prj")
    if prj_file.exists():
        prj_file.unlink()

    result = validate_geospatial_file({"local_path": str(path)})
    assert result["readable"] is True
    assert result["crs_valid"] is False
    assert result["spatial_validation_passed"] is False

def test_raster_geotiff_validation(tmp_path):
    path = tmp_path / "test.tif"

    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        height=2,
        width=2,
        count=1,
        dtype="uint8",
        crs="EPSG:4326",
        transform=from_origin(73.0, 17.0, 0.01, 0.01),
    ) as dst:
        dst.write(np.array([[1, 2], [3, 4]], dtype="uint8"), 1)

    result = validate_geospatial_file({"local_path": str(path)})

    assert result["readable"] is True
    assert result["crs_valid"] is True
    assert result["spatial_validation_passed"] is True


def test_vector_coverage_intersection(tmp_path):
    path = tmp_path / "coverage.geojson"

    gdf = gpd.GeoDataFrame(
        {"name": ["Test"]},
        geometry=[Point(73.30, 16.99)],
        crs="EPSG:4326",
    )
    gdf.to_file(path, driver="GeoJSON")

    result = validate_geospatial_file(
        {"local_path": str(path)},
        expected_bounds=(73.0, 16.5, 74.0, 17.5),
    )

    assert result["coverage_intersects"] is True
    assert result["spatial_validation_passed"] is True


def test_outside_coverage_is_rejected(tmp_path):
    path = tmp_path / "outside.geojson"

    gdf = gpd.GeoDataFrame(
        {"name": ["Outside"]},
        geometry=[Point(75.0, 19.0)],
        crs="EPSG:4326",
    )
    gdf.to_file(path, driver="GeoJSON")

    result = validate_geospatial_file(
        {"local_path": str(path)},
        expected_bounds=(73.0, 16.5, 74.0, 17.5),
    )

    assert result["coverage_intersects"] is False
    assert result["spatial_validation_passed"] is False


def test_missing_file_is_rejected():
    result = validate_geospatial_file(
        {"local_path": "nonexistent.geojson"}
    )

    assert result["readable"] is False
    assert result["spatial_validation_passed"] is False


def test_unverified_data_is_not_scientifically_verified():
    result = validate_geospatial_file(
        {"local_path": "missing.geojson"}
    )

    assert result["spatial_validation_passed"] is False
    assert result["errors"]
