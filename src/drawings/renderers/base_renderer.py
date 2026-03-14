import math
import re
from dataclasses import dataclass
from typing import Any

from ezdxf.document import Drawing
from ezdxf.layouts import Modelspace

from src.drawings.dxf_configuration import LayerName, DxfColoursCad
from src.models import PointModel
from src.report_utils import string_to_float

CABLE_MAP = {
    '100': {
        'string_cable': {
            "cable_layer": LayerName.string_cable_layer.value,
            "true_colour": DxfColoursCad.STRING_CABLE.true_colour
        },
        'ac_jb_cb_cable': {
            "cable_layer": LayerName.ac_jb_cb_cable_lvac_layer.value,
            "true_colour": DxfColoursCad.AC_JB_CB_CABLE.true_colour
        },
        'ac_jb_pcu_cable': {
            "cable_layer": LayerName.ac_jb_pcu_cable_subarray_layer.value,
            "true_colour": DxfColoursCad.AC_JB_PCU_CABLE.true_colour
        },
    },
    '010': {
        'string_cable': {
            "cable_layer": LayerName.string_cable_layer.value,
            "true_colour": DxfColoursCad.STRING_CABLE.true_colour
        },
        'ac_jb_pcu_cable': {
            "cable_layer": LayerName.ac_jb_pcu_cable_layer.value,
            "true_colour": DxfColoursCad.AC_JB_PCU_CABLE.true_colour
        }
    },
    '001': {
        'string_cable': {
            "cable_layer": LayerName.string_cable_layer.value,
            "true_colour": DxfColoursCad.STRING_CABLE.true_colour
        },
        'dc_jb_pcu_cable': {
            "cable_layer": LayerName.dc_jb_pcu_cable_layer.value,
            "true_colour": DxfColoursCad.DC_JB_CB_CABLE.true_colour
        }
    }
}


@dataclass(frozen=True)
class RenderContext:
    facility: dict[str, dict[str, Any]]
    spec: dict[str, dict[str, Any]]
    drawing: Drawing
    modelspace: Modelspace
    layer: str
    colour: int
    attr_visible: bool = False
    tag: str = ''
    with_offset: bool = True


class BaseRenderer:

    def execute(self, context: RenderContext) -> None:
        self.build_layers(context)
        self.build_definitions(context)
        self.draw_entities(context)

    def build_layers(self, context: RenderContext) -> None:

        context.drawing.layers.new(
            name=context.layer,
            dxfattribs={'true_color': context.colour}
        )

    def build_definitions(self, context: RenderContext) -> None:
        pass

    def draw_entities(self, context: RenderContext) -> None:
        pass

    def _make_attribute_invisible(self, cad_reference):
        for entity in cad_reference:
            if entity.dxftype() == 'ATTDEF':
                entity.is_invisible = True

    def _set_attribute_visibility(self, cad_reference, context: RenderContext):
        for entity in cad_reference:
            if entity.dxftype() == 'ATTDEF':
                entity.is_invisible = not context.attr_visible

    def _get_entity_dimensions(self, component: dict[str, Any]) -> tuple[float, float]:
        length = component.get("length", 0)
        width = component.get("width", 0)
        return length, width

    def _calculate_zero_geometry(self, length, width, offset=0) -> list[tuple[float, float, float]]:
        sw_point = PointModel(x=offset, y=0, z=0)
        nw_point = PointModel(x=offset, y=length, z=0)
        ne_point = PointModel(x=width + offset, y=length, z=0)
        se_point = PointModel(x=width + offset, y=0, z=0)
        return list(map(lambda pt: (pt.x, pt.y), [sw_point, nw_point, ne_point, se_point, sw_point]))

    def _translate_vertices(self, component: dict[str, Any]) -> list[list[float]]:

        vertices = component.get('vertices', [])
        if self._is_auto_layout_vertices(vertices):
            vertices = self._ordered_vertices(vertices[:4])
        else:
            vertices = self._ordered_vertices([string_to_float(vertex) for vertex in vertices[:4]])
        anchor_point = vertices[0].copy()

        for vertex in vertices:
            vertex[0] -= anchor_point[0]
            vertex[1] -= anchor_point[1]
        return vertices

    def _is_auto_layout_vertices(self, vertices) -> bool:
        return (
                isinstance(vertices, list) and
                all(
                    isinstance(vertex, list) and
                    all(isinstance(coordinate, float) for coordinate in vertex)
                    for vertex in vertices
                )
        )

    def _ordered_vertices(self, points: list[tuple[float, float, float]]) -> list[list[float]]:

        centroid_x = sum(p[0] for p in points) / len(points)
        centroid_y = sum(p[1] for p in points) / len(points)

        def angle_from_centroid(p):
            return math.atan2(p[1] - centroid_y, p[0] - centroid_x)

        points_sorted = sorted(points, key=angle_from_centroid, reverse=True)
        sout_west_point = min(points_sorted, key=lambda p: (p[1], p[0]))
        south_west_index = points_sorted.index(sout_west_point)
        ordered_points = points_sorted[south_west_index:] + points_sorted[:south_west_index] + [sout_west_point]

        return [list(point) for point in ordered_points]

    def _get_table_modes(self, context: RenderContext) -> dict[str, Any]:
        model = context.facility.get('tables', {})
        tracker_modes = list(context.spec.get('trackers', {}).keys())
        table_modes = {tracker_name: {} for tracker_name in tracker_modes}
        for table in model.values():
            mode = table.get('tracker_mode')
            if mode not in table_modes:
                continue
            if not table_modes[mode]:
                table_modes[mode] = table
            if all(table_modes.values()):
                return table_modes
        return table_modes

    def _wkt_parser(self, wkt_string) -> list[tuple[float, float]]:
        number_pattern = re.compile(r'(?<=\()(.+)(?=\))')
        number_string = number_pattern.search(wkt_string).group(1).strip('() ')
        points = []
        for point_string in number_string.split(","):
            point = point_string.strip().split(" ")
            points.append((float(point[0]), float(point[1])))

        return points
