import csv

from autopv_logger.errors.errors import AutopvError


class GisSchedule:

    def __init__(self, run_definition, facility_model, with_offset, output_path, version_tag):
        self._build_catalogue = run_definition["build_catalogue"]
        self._build_config = run_definition["build_config"]
        self._facility_model = facility_model
        self._with_offset = with_offset
        self._output_path = output_path
        self._version_tag = version_tag

    def make(self, file_path):
        headers = self._gis_headers()
        components = self._generate_block_components()
        self._write_gis_schedule(file_path, headers, components)

    def _gis_headers(self):
        return ["no", "id", "block_id", "model", "type", "x_rotation", "y_rotation", "z_rotation", "length", "size",
                "current", "%_power_loss", "volt_drop", "TAG", "input_group", "GEOMETRY"]

    def _write_gis_schedule(self, file_name, header, components):
        try:
            with open(file_name, "w", newline="") as gis_schedule:
                writer = csv.writer(gis_schedule, delimiter=',', quoting=csv.QUOTE_MINIMAL)
                writer.writerow([f'#{self._version_tag}'])
                writer.writerow([])
                writer.writerow(header)
                item_no = 1
                for component in components:
                    writer.writerow([str(item_no)] + component)
                    item_no += 1
        except PermissionError as e:
            message = f"Could not open {str(e.filename)}"
            print(message)
            raise AutopvError("ARE_ERR_008", message) from e

    def _generate_block_components(self):
        block_components = self._get_dc_cable_components()
        block_components += self._get_ac_cable_components()
        block_components += self._get_box_components()
        block_components += self._get_table_components()
        block_components += self._get_trenches()
        block_components += self._get_input_group_components()

        return block_components

    def _get_dc_cable_components(self):
        dc_cables = []
        dc_cable_tags = ['string_cable', 'dc_jb_pcu_cable']
        for dc_key, dc_cable in self._facility_model['dc_cables'].items():
            for tag in dc_cable_tags:
                if dc_cable['tag'].lower() == tag:
                    dc_cables.append(self._get_cable(dc_cable, tag))
        return dc_cables

    def _get_ac_cable_components(self):
        ac_cables = []
        ac_cable_tags = ['ac_jb_cb_cable', 'ac_jb_pcu_cable']
        for ac_key, ac_cable in self._facility_model['ac_cables'].items():
            for tag in ac_cable_tags:
                if ac_cable['tag'].lower() == tag:
                    ac_cables.append(self._get_cable(ac_cable, tag))
        return ac_cables

    def _get_box_components(self):
        jb_tags = ['ac_combiner_box', 'dc_combiner_box', 'string_inverter', 'pcu', 'pts']
        collector_components = []
        collectors = self._facility_model['junction_boxes'] | self._facility_model['mvs']
        for key, collector in collectors.items():
            for tag in jb_tags:
                if collector['tag'].lower() == tag:
                    y_rotation = self._box_rotation(collector)
                    wkt = self._component_wkt(collector, length=float(self._build_catalogue[tag]['length']),
                                              width=float(self._build_catalogue[tag]['width']))
                    collector_components.append(
                        [collector['id'], collector['block_id'], self._build_catalogue[tag]['model'],
                         collector['tag'],
                         "", y_rotation, "", "", "", "", "", "", collector['tag'],
                         collector.get('input_group', ''), wkt])
        return collector_components

    def _get_table_components(self):
        table_components = []
        for key, table in self._facility_model['tables'].items():
            wkt = self._component_wkt(table, table['length'], table['width'])
            table_components += [self._get_table(table, wkt)]
            table_components += self._get_piles(table)

        for key, string in self._facility_model['strings'].items():
            wkt = self._component_wkt(string, string['length'], string['width'])
            table_components += [self._get_string(string, wkt)]

        return table_components

    def _get_trenches(self):
        trenches = []
        for key, trench in self._facility_model['trenches'].items():
            for trench_id, trench_data in trench.items():
                wkt = self._trench_wkt(trench_data)
                trenches.append(
                    [trench_data['id'], key, "", "", "", "", "", "", "", "", "", "", trench_data['tag'], "", wkt])
        return trenches

    def _get_input_group_components(self):
        groups = []
        for key, group in self._facility_model['input_groups'].items():
            y_rotation = self._component_rotation(group)
            block_id = group['id'].split('_')[1]
            groups.append(
                [group['id'], block_id, "", "", "", "", y_rotation, "", "", "", "", "",
                 "input_group",
                 group['group'], group['wkt']]
            )
        return groups

    def _get_cable(self, cable, tag):
        wkt = self._cable_wkt(cable)
        power_loss_percent = cable['circuit_power_loss_percent'] if cable.get('circuit_power_loss_percent') else cable['power_loss_percent']
        volt_drop = cable['circuit_volt_drop'] if cable.get('circuit_volt_drop') else cable['volt_drop']
        return [cable['id'], cable['block_id'], self._build_catalogue[tag]['model'],
                cable['tag'], "", "", "", round(cable['length']), self._build_catalogue[tag]['size'],
                cable['current'], round(power_loss_percent), round(volt_drop),
                cable['tag'], "", wkt]

    def _box_rotation(self, box):
        blocks = self._facility_model['blocks']
        if 'pcu' in box['tag'].lower():
            for block in blocks.values():
                if block['id'] == box['block_id']:
                    return block['block_bearing'] if self._is_north(box['orientation']) else 180 + block[
                        'block_bearing']
                return 0 if self._is_north(box['orientation']) else 180
        return 0

    def _get_table(self, table, wkt):
        return [table['id'], table['block_id'], "", "", "", "", "", "", "", "", "", "",
                table['tracker_mode'], "", wkt]

    def _get_piles(self, table):
        piles = []
        for pile_number, pile in enumerate(table['piles']):
            anchor_points = pile.split(' ')
            wkt = f'POINT( {float(anchor_points[0])} {float(anchor_points[1])} {float(anchor_points[2])}'
            block_id = table['id'].split('-')[0]
            pile_id = f"{table['id']}-P-{pile_number}"

            piles.append([pile_id, block_id, "", "", "", "", "", "", "", "", "", "", "pile", "", wkt])

        return piles

    def _get_string(self, string, wkt):
        return [string['id'], string['block_id'], "", "", 0, 0, 0, "", "", "", "", "",
                "pv_string", string['input_group'], wkt]

    def _component_rotation(self, component):
        return 0 if self._is_north(component['orientation']) else 180

    def _is_north(self, orientation):
        return orientation.lower() in ["north", "n"]

    def _cable_wkt(self, cable):
        if not self._with_offset:
            wkt = f"LINESTRING( "
            for vertex in range(len(cable['route'])):
                line_end = "" if vertex == len(cable['route']) - 1 else ", "
                wkt = wkt + str(repr(cable['route'][vertex].replace("'", ""))) + line_end
            wkt += f")"
            return wkt.replace('\'', '')
        wkt = f"LINESTRING( "
        for vertex in range(len(cable['offset_route'])):
            line_end = "" if vertex == len(cable['offset_route']) - 1 else ", "
            wkt = wkt + str(repr(cable['offset_route'][vertex])) + line_end
        wkt += f")"
        return wkt.replace('\'', '')

    def _component_wkt(self, component_data, length, width):
        anchor_point = component_data['anchor_point'].split(' ')
        elevations = component_data.get('elevation', [0, 0, 0, 0])
        x = float(anchor_point[0])
        y = float(anchor_point[1])
        south_west = f' {x:0.3f} {y:0.3f} {elevations[0]:0.3f}'
        north_west = f' {x:0.3f} {y + length:0.3f} {elevations[1]:0.3f}'
        north_east = f' {x+width:0.3f} {y + length:0.3f} {elevations[2]:0.3f}'
        south_east = f' {x+width:0.3f} {y:0.3f} {elevations[3]:0.3f}'

        return f'POLYGON(({south_east},{north_east},{north_west},{south_west},{south_east}))'

    def _trench_wkt(self, trench):
        return f"LINESTRING ( {', '.join(trench['points'])})"
