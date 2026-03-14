from ezdxf.layouts import BlockLayout
from ezdxf.math import BoundingBox2d
from matplotlib.axes import Axes


class BaseLegendRenderer:

    def render(self, block: BlockLayout, ax: Axes, anchor_point: tuple[float, float]):
        dims = self._get_dimensions(block)
        self._draw(ax, dims, anchor_point)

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

        extmin, extmax = bbox.extmin, bbox.extmax
        return [extmin.x, extmin.y, extmax.x - extmin.x, extmax.y - extmin.y]

    def _draw(self, ax: Axes, dimensions: list[float], anchor_point: tuple[float, float]):
        pass