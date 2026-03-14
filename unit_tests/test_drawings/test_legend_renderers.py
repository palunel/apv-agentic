from src.drawings.title_block.legend.legend_renderers import BaseLegendRenderer


class TestBaseLegendRenderer:

    def test_get_dimensions_line_returns_correct_bounding_box(self, block_with_line):
        renderer = BaseLegendRenderer()

        result = renderer._get_dimensions(block_with_line)

        assert result == [0.0, 0.0, 10.0, 5.0]

    def test_get_dimensions_lwpolyline_returns_correct_bounding_box(self, block_with_lwpolyline):
        renderer = BaseLegendRenderer()

        result = renderer._get_dimensions(block_with_lwpolyline)

        assert result == [0.0, 0.0, 10.0, 8.0]

    def test_get_dimensions_circle_returns_correct_bounding_box(self, block_with_circle):
        renderer = BaseLegendRenderer()

        result = renderer._get_dimensions(block_with_circle)

        assert result == [2.0, 2.0, 6.0, 6.0]

    def test_get_dimensions_empty_block_returns_default(self, empty_block):
        renderer = BaseLegendRenderer()

        result = renderer._get_dimensions(empty_block)

        assert result == [0.0, 0.0, 1.0, 1.0]


