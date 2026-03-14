import re
from dataclasses import dataclass
from typing import Any

from ezdxf.document import Drawing
from ezdxf.layouts import BlockLayout
from ezdxf.math import BoundingBox2d

from src.drawings.title_block.builders._title_block_section_template import TitleBlockSectionTemplate
from src.drawings.title_block.title_block_configuration import State, RowSpec, CellSpec, CellType
from src.drawings.utils import fmt


@dataclass
class LegendInfoEntries:
    PV_MODULE = 'PV_MODULE'
    PV_MODULE_POWER = 'PV MODULE POWER'
    PV_MODULE_DIMS = 'PV MODULE DIMENSIONS'
    INVERTER_MANUFACTURER = 'INVERTER MANUFACTURER'
    INVERTER_MODEL = 'INVERTER MODEL'
    INVERTER_RATING = 'INVERTER RATING'


class LegendInfo(TitleBlockSectionTemplate):
    ORDER = []

    def __init__(
            self, project_information: dict[str, Any], build_catalogue: dict[str, Any], build_config,
            facility_model: dict[str, Any], drawing: Drawing
    ):
        super().__init__(project_information=project_information, build_config=build_config,
                         build_catalogue=build_catalogue, facility_model=facility_model, drawing=drawing)

    def _build_state(self) -> State:
        initial_state = {}
        for block in self._drawing.blocks:
            if block.name.startswith('*'):
                continue
            geometry_entities = self._get_geometry_entities(block)
            if not geometry_entities:
                continue
            for entity in geometry_entities:
                layer = self._normalise_label(entity.dxf.layer)
                if layer not in initial_state:
                    initial_state[layer] = []
                initial_state[layer].append(self._build_entity_def(entity, block.name))
        for entity in self._get_modelspace_entities():
            layer = self._normalise_label(entity.dxf.layer)
            if layer not in initial_state:
                initial_state[layer] = []
            initial_state[layer].append(self._build_entity_def(entity, entity.dxf.layer))
        state = self._normalise_state(initial_state)
        return state

    def _normalise_state(self, state: State) -> State:
        new_state: State = {}

        for layer, entities in state.items():
            variations = {
                f'{(e.get('dimensions') or {}).get('height', 0)}{(e.get('dimensions') or {}).get('width', 0)}': e
                for e in entities
            }

            if len(variations) == 1:
                new_state.setdefault(layer, next(iter(variations.values())))
            if len(variations) > 1:
                for i, variation in enumerate(variations):
                    new_state.setdefault(f'{layer} TYPE {i + 1}', variations[variation])

        return new_state

    def _build_entity_def(self, entity, name: str) -> dict:
        bbox = self._compute_bbox([entity])
        return {
            'dimensions': {
                'width': round(bbox.size.x, 4),
                'height': round(bbox.size.y, 4),
            } if bbox.has_data else None,
            'colours': self._collect_layer_colors([entity]),
            'layer': entity.dxf.layer,
            'name': name,
            'type': entity.dxf.dxftype
        }

    def _normalise_label(self, layer: str) -> str:
        steps = [
            (r'^[A-Z]+\s*-\s*', ''),  # Remove the leading APV
            (r's(?=\s*(?:-|$))', ''),  # Singularise words between '-'
            (r'\s*[-_]\s*', ' - '),  # Normalise separators
        ]
        for pattern, replacement in steps:
            layer = re.sub(pattern, replacement, layer)
        return layer.strip().upper()

    def _get_geometry_entities(self, block) -> list:
        return [e for e in block if e.dxftype() not in ('ATTDEF', 'ATTRIB')]

    def _get_modelspace_entities(self) -> list:
        seen_layers = set()
        samples = []
        for e in self._drawing.modelspace():
            if e.dxftype() in ('ATTDEF', 'ATTRIB', 'INSERT'):
                continue
            layer = e.dxf.layer
            if layer not in seen_layers:
                seen_layers.add(layer)
                samples.append(e)
        return samples

    def _compute_bbox(self, geometry_entities: list) -> BoundingBox2d:
        bbox = BoundingBox2d()
        for entity in geometry_entities:
            dxf_type = entity.dxftype()
            try:
                if dxf_type == 'LINE':
                    bbox.extend([entity.dxf.start, entity.dxf.end])
                elif dxf_type in ('CIRCLE', 'ARC'):
                    cx, cy = entity.dxf.center.x, entity.dxf.center.y
                    r = entity.dxf.radius
                    bbox.extend([(cx - r, cy - r, 0), (cx + r, cy + r, 0)])
                elif dxf_type == 'LWPOLYLINE':
                    for pt in entity.get_points():
                        bbox.extend([(pt[0], pt[1], 0)])
                elif dxf_type == 'POLYLINE':
                    for vertex in entity.vertices:
                        bbox.extend([vertex.dxf.location])
                elif dxf_type == 'INSERT':
                    bbox.extend([entity.dxf.insert])
                elif dxf_type == 'SOLID':
                    for attr in ('vtx0', 'vtx1', 'vtx2', 'vtx3'):
                        if entity.dxf.hasattr(attr):
                            bbox.extend([entity.dxf.get(attr)])
            except Exception:
                pass
        return bbox

    def _collect_layer_colors(self, geometry_entities: list) -> dict:
        layer_colours = {}
        for entity in geometry_entities:
            layer_name = entity.dxf.layer
            if layer_name not in layer_colours:
                layer = self._drawing.layers.get(layer_name)
                if layer:
                    layer_colours = {
                        'aci_color': layer.dxf.color,
                        'rgb': layer.rgb if hasattr(layer, 'rgb') else None,
                        'true_colour': layer.dxf.true_color if layer.dxf.hasattr('true_color') else None,
                    }
        return layer_colours

    def _get_dimensions(self, block: BlockLayout) -> list[float]:
        bbox = BoundingBox2d()
        for entity in block:
            try:
                bbox.extend(entity.bbox().rect)
            except AttributeError:
                if entity.dxftype() == 'LINE':
                    start, end = entity.dxf.start, entity.dxf.end
                    bbox.extend([(start.x, start.y), (end.x, end.y)])
                elif entity.dxftype() == 'LWPOLYLINE':
                    bbox.extend(entity.get_points())
                elif entity.dxftype() == 'CIRCLE':
                    c = entity.dxf.center
                    r = entity.dxf.radius
                    bbox.extend([(c.x - r, c.y - r), (c.x + r, c.y + r)])

        if not bbox.has_data:
            return [0.0, 0.0, 1.0, 1.0]

        ext_min, ext_max = bbox.extmin, bbox.extmax
        return [ext_min.x, ext_min.y, ext_max.x - ext_min.x, ext_max.y - ext_min.y]

    def _build_row_definitions(self, state: State) -> list[RowSpec]:
        definitions = [
            RowSpec(
                tag=entity_name,
                architectures=LegendInfo.ALL_ARCHS,
                cells=[
                    CellSpec(
                        value=symbol,
                        cell_type=CellType.LEGEND_SYMBOL
                    ),
                    CellSpec(
                        value=fmt(entity_name).replace("_", " ").upper(),
                        cell_type=CellType.LEGEND_NAME
                    )

                ]
            )
            for entity_name, symbol in state.items()]
        return definitions
