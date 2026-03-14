from src.drawings.dxf_configuration import PaperSizeInches
from src.drawings.title_block.cells import LegendSymbolCell


class TestTitleBlockCells:

    def test__to_matplotlib_colour_returns_correct_true_colour(self, rectangle_entity, legend_canvas_area):

        entity = rectangle_entity
        colours = entity.get('colours')
        cell = LegendSymbolCell(legend_canvas_area, scale=0.0008374, paper_size=PaperSizeInches.A1.value)

        result = cell._to_matplotlib_colour(colours)

        assert result == '#FE6219'

    def test__to_matplotlib_colour_returns_black_if_no_true_colour(self, rectangle_entity, legend_canvas_area):

        entity = rectangle_entity
        colours = entity.get('colours')
        del colours['true_colour']
        cell = LegendSymbolCell(legend_canvas_area, scale=0.0008374, paper_size=PaperSizeInches.A1.value)

        result = cell._to_matplotlib_colour(colours)

        assert result == '#000000'
