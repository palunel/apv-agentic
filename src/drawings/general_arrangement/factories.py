from collections import defaultdict
from itertools import chain
from typing import Any

from autopv_compute_core import DxfDetailedReportInputV3, DxfDetailedReportInputV2, DxfDetailedReportInputV4, \
    DxfDetailedReportInputV5
from autopv_interactive_ui import SerialisedPVArrayLayout

from src.constants import DesignType, SINGLE_ROW
from src.drawings.dxf_configuration import DxfColoursCad
from src.drawings.base_drawing_builder import BaseDrawingBuilder
from src.drawings.general_arrangement.builders.builder_configs import DETAILED_PDF_CONFIG, CONCEPT_PDF_CONFIG, \
    CONCEPT_DXF_CONFIG, BuilderConfig, DETAILED_DXF_CONFIG
from src.models import PointModel
from src.storage import get_facility_model
from src.utils.kml import get_projected_kml_geometry
from src.utils.model_validation import get_model_version


class GaReportFactory:
    def __init__(self, run_definition, project_information, run_type, pdf=False, include_image=False):
        self._run_definition = run_definition
        self._project_information = project_information
        self._run_type = run_type
        self._pdf = pdf
        self._include_image = include_image

    def make(self):
        if self._run_type == DesignType.DETAILED.value:
            if self._pdf:
                return DetailedGaBuilderFactory(
                    self._run_definition, self._project_information, DETAILED_PDF_CONFIG, self._include_image
                ).make()
            return DetailedGaBuilderFactory(
                self._run_definition, self._project_information, DETAILED_DXF_CONFIG, self._include_image
            ).make()
        if self._pdf:
            return ConceptGaBuilderFactory(
                self._run_definition, self._project_information, CONCEPT_PDF_CONFIG, self._include_image
            ).make()
        return ConceptGaBuilderFactory(
            self._run_definition, self._project_information, CONCEPT_DXF_CONFIG, self._include_image
        ).make()


class ConceptGaBuilderFactory:

    def __init__(self, run_definition: dict[str, Any], project_information, config: BuilderConfig,
                 include_image: bool = False) -> None:
        self._run_definition = run_definition
        self._project_information = project_information
        self._include_image = include_image
        self._facility_model_keys = config.facility_model_keys
        self._layers = config.layers
        self._builder = config.builder

    def make(self) -> BaseDrawingBuilder:

        run_id = self._run_definition.get('run_id', '')
        model_versions = {
            'v1.0.0': SerialisedPVArrayLayout
        }

        facility_model = get_facility_model(run_id, self._facility_model_keys)
        version_tag, model_name = get_model_version(model_versions, facility_model['auto_layout.json'])
        projected_kml_geometry = get_projected_kml_geometry(run_id, self._run_definition)

        facility_model = self._consolidate_facility_model(facility_model)

        return self._builder(
            self._run_definition, self._project_information, facility_model, layers=self._layers,
            version_tag=version_tag, colours=DxfColoursCad, kml_geometry=projected_kml_geometry,
            include_image=self._include_image
        )

    def _consolidate_facility_model(self, facility_model):
        blocks = facility_model.get('auto_layout.json', {}).get('blocks', {})
        trackers_per_block = [block['trackers'] for block in blocks.values()]
        tables = self._create_table_objects(trackers_per_block)
        mvs = self._get_concept_mvs(blocks)
        return {'tables': tables, 'mvs': mvs, 'trackers': trackers_per_block[0]}

    def _create_table_objects(self, trackers):
        tables = {
            f'TR{index}-T{table_number}': {
                **table,
                'anchor_point': f"{table['vertices'][(table_number * 4)][0]} {table['vertices'][table_number * 4][1]}",
                'length': abs(table['vertices'][0][1] - table['vertices'][1][1]),
                'width': abs(table['vertices'][0][0] - table['vertices'][2][0]),
                'tracker_mode': table.get('mode')
            }
            for index, table in enumerate(chain.from_iterable(trackers))
            for table_number in (range(1) if table.get('type') == SINGLE_ROW else range(2))
        }
        return tables

    def _get_concept_mvs(self, blocks):
        block_mvs_vertices = defaultdict(dict)
        for block_id, block in blocks.items():
            if block.get('mvs_vertices'):
                block_mvs_vertices[block_id]['block_id'] = block_id
                block_mvs_vertices[block_id]['mvs_vertices'] = block['mvs_vertices']
                block_mvs_vertices[block_id]['anchor_point'] = PointModel(
                    x=block['mvs_vertices'][0][0], y=block['mvs_vertices'][0][1], z=0
                )
        return block_mvs_vertices


class DetailedGaBuilderFactory:

    def __init__(self, run_definition: dict[str, Any], project_information, config: BuilderConfig,
                 include_image: bool = False):
        self._run_definition = run_definition
        self._project_information = project_information
        self._include_image = include_image
        self._facility_model_keys = config.facility_model_keys
        self._layers = config.layers
        self._builder = config.builder

    def make(self):
        run_id = self._run_definition.get('run_id', '')
        model_versions = {
            'v1.0.3': DxfDetailedReportInputV5,
            'v1.0.2': DxfDetailedReportInputV4,
            'v1.0.1': DxfDetailedReportInputV3,
            'v1.0.0': DxfDetailedReportInputV2
        }

        facility_model = get_facility_model(run_id, self._facility_model_keys)
        version_tag, model_name = get_model_version(model_versions, facility_model)
        projected_kml_geometry = get_projected_kml_geometry(run_id, self._run_definition)

        return self._builder(
            self._run_definition, self._project_information, facility_model, layers=self._layers,
            version_tag=version_tag, colours=DxfColoursCad, kml_geometry=projected_kml_geometry,
            include_image=self._include_image
        )
