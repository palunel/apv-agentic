import os

import fiona
from autopv_logger.errors.errors import AutopvError
from fiona.drvsupport import supported_drivers
from pyproj import Transformer
from shapely import LineString, Point
from shapely.geometry import mapping, shape
from shapely.geometry.multipolygon import MultiPolygon
from shapely.geometry.polygon import Polygon
from shapely.ops import transform as shapely_transform
from starlette import status

from src.error_handler import handle_exception
from src.file_manager import create_reports_folder, delete_reports_folder
from src.storage import get_kml


def apply_crs_to_kml(kml_content, crs):
    reports_folder = create_reports_folder()
    file_path = os.path.join(reports_folder, "kml.kml")
    try:
        projected_kml_in_geojson = kml_to_geojson(file_path, kml_content, crs)
        return projected_kml_in_geojson
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=None, status=status.HTTP_400_BAD_REQUEST)
    finally:
        delete_reports_folder(reports_folder)


def kml_to_geojson(file_path, kml_content, crs):
    supported_drivers['KML'] = 'rw'
    with open(file_path, "w") as kml_file:
        kml_file.write(kml_content)

    with fiona.open(file_path, driver="KML") as transform_file:
        source_crs = "EPSG:4326"
        transformer = Transformer.from_crs(source_crs, crs, always_xy=True).transform
        features = []
        for feature in transform_file:
            geometry = feature["geometry"]
            if geometry:
                shapely_geom = shape(geometry)

                if isinstance(shapely_geom, (Polygon, MultiPolygon, LineString, Point)):
                    transformed_geometry = shapely_transform(transformer, shapely_geom)
                    geojson_geometry = mapping(transformed_geometry)
                    features.append({
                        "type": "Feature",
                        "geometry": geojson_geometry,
                        "properties": dict(feature["properties"])
                    })
    geojson_data = {
        "type": "FeatureCollection",
        "crs": {"name": crs},
        "features": features
    }
    return geojson_data


def get_projected_kml_geometry(run_id, run_definition):
    kml_file = get_kml(run_id)
    crs = run_definition['build_config']['site']['code']
    return apply_crs_to_kml(kml_file, crs)
