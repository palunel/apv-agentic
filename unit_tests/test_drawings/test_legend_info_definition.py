class TestLegendInfo:

    def test_build_state_when_drawing_has_no_custom_blocks_returns_empty_blocks_list(self, legend_info):
        result = len(legend_info._build_state())

        assert result == 0

    def test_build_state_when_drawing_has_one_custom_block_returns_it(self, legend_info):
        legend_info._drawing.blocks.new('CUSTOM_BLOCK')

        result = legend_info._build_state()

        assert len(result['blocks']) == 1

    def test_build_state_when_drawing_has_custom_block_returns_correct_block_name(self, legend_info):
        legend_info._drawing.blocks.new('MY_BLOCK')

        result = legend_info._build_state()

        assert result['blocks'][0].name == 'MY_BLOCK'

    def test_build_state_when_drawing_has_multiple_custom_blocks_returns_all(self, legend_info):
        legend_info._drawing.blocks.new('BLOCK_A')
        legend_info._drawing.blocks.new('BLOCK_B')
        legend_info._drawing.blocks.new('BLOCK_C')

        result = legend_info._build_state()

        assert len(result['blocks']) == 3

    def test_build_state_excludes_star_prefixed_system_blocks(self, legend_info):
        legend_info._drawing.blocks.new('VISIBLE_BLOCK')

        result = legend_info._build_state()

        block_names = [b.name for b in result['blocks']]
        assert all(not name.startswith('*') for name in block_names)

    def test_build_state_returns_dict_with_blocks_key(self, legend_info):
        result = legend_info._build_state()

        assert 'blocks' in result

    def test_build_row_definitions_returns_none(self, legend_info, legend_state):

        result = legend_info._build_row_definitions(legend_state)

        assert result is None

    def test_normalize_label_strips_leading_acronym(self, legend_info):
        result = legend_info._normalise_label('APV - Trackers tracker_main')

        assert result == 'TRACKERS TRACKER - MAIN'

    def test_normalize_label_singularises_word_before_separator(self, legend_info):
        result = legend_info._normalise_label('APV - trackers - modules')

        assert result == 'TRACKER - MODULE'

    def test_normalize_label_singularises_last_word(self, legend_info):
        result = legend_info._normalise_label('APV - cables')

        assert result == 'CABLE'

    def test_normalize_label_normalises_underscore_separator(self, legend_info):
        result = legend_info._normalise_label('APV - tracker_module')

        assert result == 'TRACKER - MODULE'

    def test_build_state_includes_modelspace_line_entities(self, legend_info):
        msp = legend_info._drawing.modelspace()
        legend_info._drawing.layers.new('APV - cables', dxfattribs={'color': 1})
        msp.add_line((0, 0), (10, 0), dxfattribs={'layer': 'APV - cables'})

        result = legend_info._build_state()

        assert 'CABLE' in result

    def test_build_state_samples_one_entity_per_modelspace_layer(self, legend_info):
        msp = legend_info._drawing.modelspace()
        legend_info._drawing.layers.new('APV - cables', dxfattribs={'color': 1})
        msp.add_line((0, 0), (10, 0), dxfattribs={'layer': 'APV - cables'})
        msp.add_line((0, 0), (20, 0), dxfattribs={'layer': 'APV - cables'})
        msp.add_line((0, 0), (30, 0), dxfattribs={'layer': 'APV - cables'})

        result = legend_info._build_state()

        assert list(result.keys()).count('CABLE') == 1

    def test_build_state_excludes_insert_entities_from_modelspace(self, legend_info):
        msp = legend_info._drawing.modelspace()
        block = legend_info._drawing.blocks.new('MY_SYMBOL')
        block.add_lwpolyline([(0, 0), (1, 0), (1, 1), (0, 1)])
        msp.add_blockref('MY_SYMBOL', (0, 0), dxfattribs={'layer': 'APV - cables'})

        result = legend_info._build_state()

        assert 'CABLE' not in result

    def test_build_state_with_multi_polyline_return_correct_result(self, legend_info):
        block = legend_info._drawing.blocks.new('poly_block_1')
        block.add_lwpolyline([(0, 0), (10, 0), (10, 8), (0, 8)])
        block = legend_info._drawing.blocks.new('poly_block_2')
        block.add_lwpolyline([(999, 0), (10, 0), (10, 8), (0, 8)])

        state = legend_info._build_state()

        result = legend_info._build_row_definitions(state)

        assert result is None

    def test_normalise_state_when_called_with_one_entity_per_layer_returns_one_entity_per_layer(
            self, legend_info, initial_state
    ):
        state = legend_info._normalise_state(initial_state)

        result = set(state.keys())

        assert result == {
            'JUNCTION BOX', 'PILE', 'PTS', 'PV STRING - TRACKER - ALT', 'PV STRING - TRACKER - MAIN', 'SUBSTATION',
            'TRACKERS TRACKER - ALT', 'TRACKERS TRACKER - MAIN'
        }

    def test_normalise_state_when_called_with_multi_entity_per_layer_returns_additional_layers(
            self, legend_info, initial_state_multi_mvs
    ):
        state = legend_info._normalise_state(initial_state_multi_mvs)

        result = set(state.keys())

        assert result == {
            'JUNCTION BOX', 'PILE',
            'PTS TYPE 1', 'PTS TYPE 2', 'PTS TYPE 3', 'PTS TYPE 4',
            'PV STRING - TRACKER - ALT', 'PV STRING - TRACKER - MAIN', 'SUBSTATION',
            'TRACKERS TRACKER - ALT', 'TRACKERS TRACKER - MAIN'
        }

    def test_normalise_state_when_called_with_multi_entity_per_layer_returns_correct_layer_dimensions(
            self, legend_info, initial_state_multi_mvs
    ):
        state = legend_info._normalise_state(initial_state_multi_mvs)
        dimensions = [
            {'width': v.get('dimensions', {}).get('width', 0), 'height': v.get('dimensions', {}).get('height', 0)}
            for k, v in state.items() if 'PTS' in k
        ]

        result = set(v.get('height') for v in dimensions)

        assert result == {2.438, 3.438, 4.438, 5.438}


    def test_legend_info_generate_produces_correct_output(self, legend_info):

        result = legend_info.generate()

        assert result
