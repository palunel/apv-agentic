from typing import Any

from autopv_compute_core import SubstationOutputV1

from src.constants import EAST_WEST, NORTH_SOUTH, SINGLE_ROW
from src.drawings.dxf_configuration import LayerName, GeometryType, ConstraintType, AttributeTag
from src.drawings.renderers.base_renderer import CABLE_MAP, RenderContext, BaseRenderer
from src.models import PointModel
from src.report_utils import text_to_values
from src.utils.model_validation import matches_type


class TablesRenderer(BaseRenderer):

    def build_definitions(self, context: RenderContext) -> None:
        modes = self._get_table_modes(context)
        for table_name, table in modes.items():
            if table:
                self._define_table(context, table_name, table)

    def _define_table(self, context: RenderContext, table_name: str, table: dict) -> None:
        pv_table = context.drawing.blocks.new(name=table_name)
        pv_table.add_attdef(
            AttributeTag.block_id_tag.value, dxfattribs={'height': 0.05}
        ).set_placement((0.1, 0.1))
        pv_table.add_attdef(
            AttributeTag.tier_tag.value, dxfattribs={'height': 0.05}
        ).set_placement((0.1, 0.2))

        self._set_attribute_visibility(pv_table, context)
        zero_reference_geometry = (
            self._translate_vertices(table)
            if 'vertices' in table else
            self._calculate_zero_geometry(*self._get_entity_dimensions(table))
        )
        pv_table.add_lwpolyline(
            zero_reference_geometry, dxfattribs={"layer": context.layer}
        )

    def draw_entities(self, context: RenderContext) -> None:

        model = context.facility.get('tables', {})
        for table_id, table in model.items():
            table_anchor_point = PointModel(**text_to_values(table.get('anchor_point', '0 0 0')))
            context.modelspace.add_blockref(
                name=table['tracker_mode'],
                insert=(table_anchor_point.x, table_anchor_point.y),
                dxfattribs={"layer": context.layer}
            ).add_auto_attribs(
                {AttributeTag.block_id_tag.value: table.get('block_id', '99'),
                 AttributeTag.tier_tag.value: table.get('tier', '99')}
            )


class TrackersRenderer(TablesRenderer):

    def build_layers(self, context: RenderContext) -> None:
        modes = self._get_table_modes(context)
        for table_name, table in modes.items():
            context.drawing.layers.new(
                name=f"{context.layer} {table_name}",
                dxfattribs={'true_color': context.colour}
            )

    def _define_table(self, context: RenderContext, table_name: str, table: dict) -> None:

        pv_table = context.drawing.blocks.new(name=table_name)
        pv_table.add_attdef(
            AttributeTag.block_id_tag.value, dxfattribs={'height': 0.05}
        ).set_placement((0.1, 0.1))
        pv_table.add_attdef(
            AttributeTag.tier_tag.value, dxfattribs={'height': 0.05}
        ).set_placement((0.1, 0.2))

        for table_index in (range(1) if table.get('type') == SINGLE_ROW else range(2)):
            pitch_adjustment = table_index * context.spec.get('pv_array_geometry', {}).get('pitch', 0)
            zero_reference_geometry = (
                self._translate_vertices(table)
                if 'vertices' in table else
                self._calculate_zero_geometry(*self._get_entity_dimensions(table), pitch_adjustment)
            )
            pv_table.add_lwpolyline(
                zero_reference_geometry,
                dxfattribs={"layer": f"{context.layer} {table_name}"}
            )

    def draw_entities(self, context: RenderContext) -> None:

        trackers = context.facility.get('trackers', [])
        for tracker in trackers:
            tracker_anchor_point = tracker.get('vertices', [])[0]
            tracker_mode = tracker.get('mode', 'tracker_main')
            context.modelspace.add_blockref(
                name=tracker_mode,
                insert=(tracker_anchor_point[0], tracker_anchor_point[1]),
                dxfattribs={"layer": f"{LayerName.pv_tracker_layer.value} {tracker_mode}"}
            ).add_auto_attribs(
                {
                    AttributeTag.block_id_tag.value: tracker.get('block_id', '99'),
                    AttributeTag.tier_tag.value: tracker.get('tier', '99')
                }
            )


class SubstationRenderer(BaseRenderer):

    def build_definitions(self, context: RenderContext) -> None:
        substation_model = context.facility.get('substation', {})
        substation_id = next(iter(substation_model.keys()), "") if substation_model else ""
        substation_definition = substation_model.get(substation_id, {})

        if self._is_valid_model(substation_definition):
            entity_name = context.tag
            substation = context.drawing.blocks.new(name=entity_name)
            substation.add_attdef(context.tag, dxfattribs={'height': 0.05}).set_placement((0.1, 0.1))
            self._set_attribute_visibility(substation, context)

            zero_reference_geometry = (
                self._translate_vertices(substation_definition)
                if 'vertices' in substation_definition else
                self._calculate_zero_geometry(*self._get_entity_dimensions(substation_definition))
            )

            substation.add_lwpolyline(zero_reference_geometry, dxfattribs={"layer": context.layer})

    def draw_entities(self, context: RenderContext) -> None:
        substation_model = context.facility.get('substation', {})
        substation_id = next(iter(substation_model.keys()), "") if substation_model else ""
        substation_definition = substation_model.get(substation_id, {})

        if self._is_valid_model(substation_definition):
            substation_anchor = PointModel(**text_to_values(substation_definition.get('anchor_point', "0 0 0")))
            context.modelspace.add_blockref(
                name="substation",
                insert=(substation_anchor.x, substation_anchor.y),
                dxfattribs={"layer": context.layer}
            ).add_auto_attribs({context.tag: substation_id})

    def _is_valid_model(self, substation_definition: str | dict):
        return isinstance(substation_definition, dict) and matches_type(substation_definition, SubstationOutputV1)


class StringsRenderer(BaseRenderer):

    def build_layers(self, context: RenderContext) -> None:
        tracker_modes = self._get_table_modes(context)
        for tracker_no, tracker_name in enumerate(tracker_modes):
            context.drawing.layers.new(name=f'{context.layer} {tracker_name}',
                                       dxfattribs={"true_color": context.colour}, )

    def build_definitions(self, context: RenderContext) -> None:
        model = context.facility.get('strings', {})
        string_lengths = set(self._get_string_length(model[string_id]) for string_id in model)
        string_length_no_motor_gap = min(string_lengths)
        string_length_with_motor_gap = max(string_lengths)

        modes = self._get_table_modes(context)
        string_block_names = self._get_string_names(modes=modes)
        string_blocks = {string_names: [context.drawing.blocks.new(name=string_names), tracker_name] for
                         string_names, tracker_name in string_block_names.items()}

        for pv_string_name, string_attributes in string_blocks.items():
            string_attributes[0].add_attdef(
                AttributeTag.block_id_tag.value, dxfattribs={'height': 0.05}
            ).set_placement((0.9, 0.1))
            string_attributes[0].add_attdef(
                AttributeTag.component_id_tag.value, dxfattribs={'height': 0.05}
            ).set_placement((0.9, 0.2))
            string_attributes[0].add_attdef(
                AttributeTag.input_group_tag.value, dxfattribs={'height': 0.05}
            ).set_placement((0.9, 0.3))
            string_attributes[0].add_attdef(
                AttributeTag.tier_tag.value, dxfattribs={'height': 0.05}
            ).set_placement((0.9, 0.4))
            string_attributes[0].add_attdef(
                AttributeTag.orientation_tag.value, dxfattribs={'height': 0.05}
            ).set_placement((0.9, 0.5))

            self._set_attribute_visibility(string_attributes[0], context)
            layer_name = f"{context.layer} {string_attributes[1]}"
            string_length = (
                string_length_no_motor_gap
                if not self._has_motor_gap(pv_string_name) else
                string_length_with_motor_gap
            )
            string = model[next(iter(model))]
            string_width = (
                self._string_width(string)
                if 'vertices' in string else
                string["width"]
            )

            zero_reference_geometry = (
                self._translate_vertices(string)
                if 'vertices' in string else
                self._calculate_zero_geometry(string_length, string_width)
            )
            string_attributes[0].add_lwpolyline(zero_reference_geometry, dxfattribs={"layer": layer_name})

    def draw_entities(self, context: RenderContext) -> None:
        tables = context.facility.get('tables', {})
        model = context.facility.get('strings', {})
        string_lengths = set(self._get_string_length(model[string_id]) for string_id in model)
        string_length_plus_motor_gap = max(string_lengths) if string_lengths else 0

        for string_id, string in model.items():
            has_motor_gap = self._get_string_length(string) == string_length_plus_motor_gap
            table_id = model.get(string_id).get('table_id', "")
            mode = f"{tables.get(table_id, {}).get('tracker_mode', '')}"
            entity_name = f"string_{mode}"
            if has_motor_gap:
                entity_name += "_motor_gap"
            layer_name = f"{context.layer} {mode}"

            string_anchor_point = PointModel(**text_to_values(string['anchor_point']))
            context.modelspace.add_blockref(
                name=entity_name,
                insert=(string_anchor_point.x, string_anchor_point.y),
                dxfattribs={"layer": layer_name}
            ).add_auto_attribs(
                {
                    AttributeTag.block_id_tag.value: string.get('block_id', ''),
                    AttributeTag.component_id_tag.value: string_id,
                    AttributeTag.input_group_tag.value: string.get('input_group', ''),
                    AttributeTag.tier_tag.value: string.get('tier', ''),
                    AttributeTag.orientation_tag.value: string.get('orientation', ''),
                }
            )

    def _get_string_length(self, component: dict[str, Any]) -> float:
        return self._string_length(component) if 'vertices' in component else component.get('length', 0)

    def _string_length(self, string: dict[str, Any]) -> float:
        vertices = string.get('vertices', [])
        ys = [text_to_values(vertex).get('y', 0) for vertex in vertices]
        return max(ys) - min(ys)

    def _string_width(self, string: dict[str, Any]) -> float:
        vertices = string.get('vertices', [])
        xs = [text_to_values(vertex).get('x', 0) for vertex in vertices]
        return max(xs) - min(xs)

    def _get_string_names(self, modes) -> dict[str, str]:
        strings = {f"string_{tracker_name}": tracker_name for tracker_name in modes}
        strings_motor_gap = {f"string_{tracker_name}_motor_gap": tracker_name for tracker_name in modes}
        strings.update(strings_motor_gap)
        return strings

    def _has_motor_gap(self, string_name: str) -> bool:
        return 'motor_gap' in string_name


class BorderRenderer(BaseRenderer):

    def draw_entities(self, context: RenderContext) -> None:
        for group in context.facility.get(context.tag, {}).values():
            if group['wkt']:
                context.modelspace.add_lwpolyline(
                    self._wkt_parser(group['wkt']), dxfattribs={"layer": context.layer}
                )


class PilesRenderer(BaseRenderer):

    def build_definitions(self, context: RenderContext) -> None:
        pv_pile = context.drawing.blocks.new(name="pile")
        pv_pile.add_attdef(AttributeTag.block_id_tag.value, dxfattribs={'height': 0.05}).set_placement(
            (-0.35, -0.1))
        self._set_attribute_visibility(pv_pile, context)
        pv_pile.add_circle(center=(0, 0), radius=0.15, dxfattribs={"layer": context.layer})

    def draw_entities(self, context: RenderContext) -> None:
        model = context.facility.get('tables', {})
        for table_id, table in model.items():
            piles = table.get('piles', {})
            for pile in piles:
                anchor_point = PointModel(**text_to_values(pile))
                context.modelspace.add_blockref(
                    name="pile", insert=(anchor_point.x, anchor_point.y),
                    dxfattribs={"layer": context.layer}
                ).add_auto_attribs({
                    AttributeTag.block_id_tag.value: table.get('block_id', '0')}
                )


class JunctionBoxRenderer(BaseRenderer):

    def build_definitions(self, context: RenderContext) -> None:
        model = context.facility.get('junction_boxes', {})
        unique_boxes = self._find_unique_boxes(model)
        for box in unique_boxes:
            jb_box_name = f"{box['tag']}"
            entity = context.spec.get(jb_box_name, {})
            jb_box = context.drawing.blocks.new(name=jb_box_name)
            jb_box.add_attdef(
                AttributeTag.block_id_tag.value, dxfattribs={'height': 0.05}
            ).set_placement((0.1, 0.1))
            jb_box.add_attdef(
                AttributeTag.component_id_tag.value, dxfattribs={'height': 0.05}
            ).set_placement((0.1, 0.2))

            self._set_attribute_visibility(jb_box, context)

            zero_reference_geometry = (
                self._translate_vertices(box)
                if 'vertices' in box else
                self._calculate_zero_geometry(*self._get_entity_dimensions(entity))
            )

            jb_box.add_lwpolyline(zero_reference_geometry, dxfattribs={"layer": context.layer})

    def _find_unique_boxes(self, junction_boxes: dict[str, dict[str, str]]):
        box_type = []
        unique_boxes = []
        for box in junction_boxes.values():
            if box['tag'] not in box_type:
                box_type.append(box['tag'])
                unique_boxes.append(box)
        return unique_boxes

    def draw_entities(self, context: RenderContext) -> None:
        model = context.facility.get('junction_boxes', {})
        for box_id, box in model.items():
            entity_name = f"{box['tag']}"
            box_anchor_point = PointModel(**text_to_values(box['anchor_point']))
            context.modelspace.add_blockref(
                name=entity_name,
                insert=(box_anchor_point.x, box_anchor_point.y),
                dxfattribs={"layer": context.layer}
            ).add_auto_attribs(
                {AttributeTag.block_id_tag.value: box['block_id'],
                 AttributeTag.component_id_tag.value: box_id}
            )


class MvsRenderer(BaseRenderer):

    def build_definitions(self, context: RenderContext) -> None:
        model = context.facility.get('mvs', {})
        for mvs_id, mvs in model.items():
            entity = context.drawing.blocks.new(name=f"MVS {mvs_id}")
            entity.add_attdef(AttributeTag.block_id_tag.value, dxfattribs={'height': 0.05}).set_placement(
                (0.1, 0.1))
            entity.add_attdef(AttributeTag.min_boxes_tag.value, dxfattribs={'height': 0.05}).set_placement(
                (0.1, 0.2))
            entity.add_attdef(AttributeTag.pcu_corridor_tag.value, dxfattribs={'height': 0.05}).set_placement(
                (0.1, 0.3))

            self._set_attribute_visibility(entity, context)
            zero_reference_geometry = (
                self._translate_vertices(mvs)
                if 'vertices' in mvs else
                self._calculate_zero_geometry(*self._get_mvs_orientation_dimensions(context))
            )
            entity.add_lwpolyline(zero_reference_geometry, dxfattribs={"layer": context.layer})

    def _get_mvs_orientation_dimensions(self, context: RenderContext):
        mvs_s = context.facility.get('mvs', {})
        mvs_id = next((k for k, v in mvs_s.items() if v is not None), None)
        mvs = mvs_s[mvs_id].get('tag', 'pcu')
        if context.spec.get('site', {}).get('orientation', EAST_WEST) == NORTH_SOUTH:
            length = context.spec.get(mvs, {}).get('width', 0)
            width = context.spec.get(mvs, {}).get('length', 0)
        else:
            length = context.spec.get(mvs, {}).get('length', 0)
            width = context.spec.get(mvs, {}).get('width', 0)
        return length, width

    def draw_entities(self, context: RenderContext) -> None:
        model = context.facility.get('mvs', {})
        for mvs_id, mvs in model.items():
            anchor = mvs.get('anchor_point', None)
            anchor_point = PointModel(**text_to_values(anchor)) if isinstance(anchor, str) else anchor
            box_count = len(mvs.get('input_sources', []))
            context.modelspace.add_blockref(
                name=f"MVS {mvs_id}",
                insert=(anchor_point.x, anchor_point.y),
                dxfattribs={"layer": context.layer}
            ).add_auto_attribs(
                {
                    AttributeTag.block_id_tag.value: mvs['block_id'],
                    AttributeTag.min_boxes_tag.value: str(box_count) if box_count > 0 else '99',
                    AttributeTag.pcu_corridor_tag.value: '0'
                }
            )


class CablesRenderer(BaseRenderer):

    def build_layers(self, context: RenderContext) -> None:
        architecture = context.spec.get("site", {}).get("architecture", "")
        cable_mapping = CABLE_MAP.get(architecture, {})
        if cable_mapping:
            for cable_layer_details in cable_mapping.values():
                context.drawing.layers.new(
                    name=cable_layer_details["cable_layer"],
                    dxfattribs={"true_color": cable_layer_details["true_colour"]},
                )

    def draw_entities(self, context: RenderContext) -> None:
        cables = context.facility.get('ac_cables', {}) | context.facility.get('dc_cables', {})
        spec = context.spec
        cable_mapping = CABLE_MAP[spec.get("site", {}).get("architecture", '')]
        for cable in cables.values():
            points = self._get_cable_route(cable, context.with_offset)
            cable_layer_details = cable_mapping[cable['tag']]
            context.modelspace.add_lwpolyline(points, dxfattribs={"layer": cable_layer_details['cable_layer']})

    def _get_cable_route(self, cable, with_offset):
        route_key = 'offset_route' if with_offset else 'route'
        points = []
        for anchor_point in cable[route_key]:
            parsed_point = text_to_values(anchor_point)
            points.append((parsed_point['x'], parsed_point['y']))
        return points


class VersionRenderer(BaseRenderer):

    def draw_entities(self, context: RenderContext) -> None:
        dev_areas = [
            feature for feature in context.facility.get('features', {})
            if
            self._is_dev_area(feature) and self._is_polygon(feature)
        ]
        if dev_areas:
            lowest_point = min(dev_areas[0]['geometry']['coordinates'][0], key=lambda point: (point[1], point[0]))
            context.modelspace.add_text(context.tag, dxfattribs={
                "insert": (lowest_point[0], lowest_point[1] - 2),
                "layer": context.layer,
                "height": 1,
            })

    def _is_dev_area(self, feature: str) -> bool:
        return ConstraintType.DEV.value in feature.get('properties', {}).get('Name', '').lower()

    def _is_polygon(self, feature) -> bool:
        return feature['geometry']['type'] == GeometryType.POLYGON.value


class KmlRenderer(BaseRenderer):

    def draw_entities(self, context: RenderContext) -> None:
        if geometries := context.facility:
            for feature in geometries['features']:
                if context.tag in feature.get('properties', {}).get('Name', '').lower():
                    self._draw_geometry(feature, context)

    def _draw_geometry(self, feature, context: RenderContext):
        if self._is_polygon(feature):
            context.modelspace.add_lwpolyline(
                feature['geometry']['coordinates'][0], dxfattribs={"layer": context.layer}
            )
        elif self._is_line_string(feature):
            context.modelspace.add_lwpolyline(
                feature['geometry']['coordinates'], dxfattribs={"layer": context.layer}
            )
        elif self._is_point(feature):
            context.modelspace.add_point(
                feature['geometry']['coordinates'], dxfattribs={"layer": context.layer}
            )

    def _is_polygon(self, feature) -> bool:
        return feature['geometry']['type'] == GeometryType.POLYGON.value

    def _is_line_string(self, feature) -> bool:
        return feature['geometry']['type'] == GeometryType.LINESTRING.value

    def _is_point(self, feature) -> bool:
        return feature['geometry']['type'] == GeometryType.POINT.value
