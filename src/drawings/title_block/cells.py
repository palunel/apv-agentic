from abc import ABC
from typing import Tuple, Any

from autopv_logger.errors.errors import AutopvError
from matplotlib import image as mpimg
from matplotlib.axes import Axes
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
import matplotlib.lines as lines
from matplotlib.patches import Rectangle, Circle
from matplotlib.textpath import TextPath

from src.constants import CAD_FONT_BOLD, \
    CAD_FONT_NORMAL, \
    POINTS_PER_INCH
from src.drawings.dxf_configuration import CanvasArea, FontWeight
from src.drawings.title_block.title_block_configuration import HorizontalAlignment, VerticalAlignment


class _BaseCell:

    def __init__(self, size: CanvasArea, scale: float, paper_size: Tuple[float, float],
                 h_align: HorizontalAlignment | None = None, v_align: VerticalAlignment | None = None,
                 v_padding: float = 0, h_padding: float = 0):
        self._size: CanvasArea = size
        self._scale = scale
        self._paper_size_in: Tuple[float, float] = paper_size
        self._v_align: VerticalAlignment = v_align
        self._h_align: HorizontalAlignment = h_align
        self._h_padding = h_padding
        self._v_padding = v_padding

    def make(self, ax: Axes, content: Any, line_width: float):
        pass

    def _make_border(
            self, ax: Axes, line_width: float, line_style: str = '-'):
        ax.add_patch(
            Rectangle(
                (self._size.x0, self._size.y0),
                height=self._size.height,
                width=self._size.width,
                fill=False,
                linewidth=line_width,
                linestyle=line_style,
                transform=ax.transAxes,
                clip_on=False,
            )
        )

    def _to_matplotlib_colour(self, colours: dict[str, Any]) -> str:
        """Returns a matplotlib-compatible colour string from an ezdxf layer."""
        true_colour = colours.get('true_colour')
        if true_colour:
            r = (true_colour >> 16) & 0xFF
            g = (true_colour >> 8) & 0xFF
            b = true_colour & 0xFF
            return f'#{r:02X}{g:02X}{b:02X}'
        return '#000000'


class TitleCell(_BaseCell):

    def __init__(self, size: CanvasArea, scale: float, paper_size: Tuple[float, float],
                 h_align: HorizontalAlignment | None = None,
                 v_align: VerticalAlignment | None = None, v_padding: float = 0, h_padding: float = 0):
        super().__init__(size, scale, paper_size, h_align, v_align, v_padding, h_padding)

    def make(self, ax: Axes, line_width: float, line_style: str = '-'):
        border = Line2D(
            [self._size.x0, self._size.x0],
            [self._size.y0, self._size.y0 + self._size.height],
            transform=ax.transAxes,
            linestyle=line_style,
            linewidth=line_width,
            color="black",
        )

        ax.add_line(border)


class TextCell(_BaseCell):

    def __init__(
            self, size: CanvasArea, scale: float, paper_size_in: Tuple[float, float], h_align: HorizontalAlignment,
            v_align: VerticalAlignment, font_size: float, h_padding: float, v_padding: float, fill: bool,
            face_colour: str, font_weight: FontWeight = FontWeight.NORMAL, font_colour: str = 'black',
            edge_colour: str = 'black'
    ):
        super().__init__(size, scale, paper_size_in, h_align, v_align, v_padding, h_padding)

        self._font_size = font_size
        self._font_colour = font_colour
        self._font_weight = font_weight
        self._font_properties = self._get_font_properties(self._font_weight)
        self._fill = fill
        self._face_colour = face_colour
        self._edge_colour = edge_colour

    def make(self, ax: Axes, content: str, line_width: float) -> None:

        self._make_border(ax, line_width)
        x0 = self._text_x0(content, self._size.x0, self._h_align, self._h_padding)
        y0 = self._text_y0(content, self._size.y0, self._v_align, self._v_padding)
        ax.text(x0, y0, content, fontsize=self._font_size, color=self._font_colour, transform=ax.transAxes,
                clip_on=False)

    def _make_border(self, ax: Axes, line_width: float, line_style: str = '-'):
        ax.add_patch(
            Rectangle(
                (self._size.x0, self._size.y0),
                height=self._size.height,
                width=self._size.width,
                fill=self._fill,
                facecolor=self._face_colour,
                edgecolor=self._edge_colour,
                linewidth=line_width,
                linestyle=line_style,
                transform=ax.transAxes,
                clip_on=False,
            )
        )

    def _get_font_properties(self, font_weight: FontWeight):
        font = CAD_FONT_BOLD if font_weight is FontWeight.BOLD else CAD_FONT_NORMAL
        weight = "bold" if font is CAD_FONT_BOLD else "normal"
        font_props = FontProperties(
            fname=font,
            size=self._font_size,
            weight=weight
        )
        return font_props

    def _text_width(self, text: str) -> float:
        if len(text) > 0:
            text_path = TextPath((0, 0), text, prop=self._font_properties)
            return float(text_path.get_extents().width) / POINTS_PER_INCH / self._paper_size_in[0]
        return 0

    def _text_height(self, text: str) -> float:
        if len(text) > 0:
            text_path = TextPath((0, 0), text, prop=self._font_properties)
            return float(text_path.get_extents().height / POINTS_PER_INCH) / self._paper_size_in[1]
        return 0

    @property
    def width(self):
        return self._size.width

    @property
    def height(self):
        return self._size.height

    def _text_x0(self, text: str, ref_x: float, h_align: HorizontalAlignment, h_padding: float) -> float:
        cell_width = self._size.width
        text_width = self._text_width(text)

        if h_align is HorizontalAlignment.CENTRE:
            return ref_x + (cell_width - text_width) / 2
        if h_align is HorizontalAlignment.LEFT:
            return ref_x + h_padding
        if h_align is HorizontalAlignment.RIGHT:
            return ref_x + cell_width - (text_width + h_padding)
        return 0

    def _text_y0(self, text: str, ref_y: float, v_align: VerticalAlignment, v_padding: float) -> float:
        cell_height = self._size.height
        text_height = self._text_height(text)

        if v_align is VerticalAlignment.CENTRE:
            return ref_y + (cell_height - text_height) / 2
        if v_align is VerticalAlignment.TOP:
            return ref_y + cell_height - v_padding - text_height
        if v_align is VerticalAlignment.BOTTOM:
            return ref_y + v_padding
        return 0


class LegendEntity(ABC):

    def draw(self, ax: Axes, x0: float, y0: float, colour: str, **kwargs) -> None:
        pass


class LegendRectangle(LegendEntity):

    def draw(self, ax: Axes, x0: float, y0: float, colour: str, **kwargs) -> None:
        height = kwargs.get('height', None)
        width = kwargs.get('width', None)

        if not (height and width):
            raise AutopvError('ARE_ERR_013', 'Could not find attributes "width" or "height".')

        if height > width:
            temp = height
            height = width
            width = temp
        ax.add_patch(Rectangle(
            (x0, y0 + height / 2),
            height=height,
            fill=False,
            width=width,
            edgecolor=colour,
            facecolor=None,
            transform=ax.transAxes,
            clip_on=False,
        ))


class LegendLine(LegendEntity):

    def draw(self, ax: Axes, x0: float, y0: float, colour: str, **kwargs) -> None:
        height = kwargs.get('height', None)
        width = kwargs.get('width', None)
        length = max(width, height)
        ax.add_line(
            lines.Line2D(
                xdata=[x0, x0+length],
                ydata=[y0, y0],
                color=colour,
                linewidth=2
            )
        )


class LegendCircle(LegendEntity):

    def draw(self, ax: Axes, x0: float, y0: float, colour: str, **kwargs) -> None:
        radius = kwargs.get('height', None)

        if not radius:
            raise AutopvError('ARE_ERR_014', 'Could not find attributes "radius".')

        ax.add_patch(Circle(
            (x0, y0),
            radius=radius,
            edgecolor=colour,
            transform=ax.transAxes,
            clip_on=False,
        ))

class LegendText(LegendEntity):

    def draw(self, ax: Axes, x0: float, y0: float, colour: str, **kwargs) -> None:
        pass

class LegendSymbolCell(_BaseCell):

    def __init__(self, size: CanvasArea, scale: float, paper_size: Tuple[float, float]):
        super().__init__(size, scale, paper_size)

    def make(self, ax: Axes, entity, line_width: float):
        drafters = {
            'LWPOLYLINE': LegendRectangle,
            'LINE': self._line,
            'CIRCLE': LegendCircle,
            'TEXT': LegendText
        }

        paper_aspect = self._paper_size_in[0] / self._paper_size_in[1]
        return drafters.get(entity.get('type'))().draw(
            ax=ax,
            x0=self._size.x0,
            y0=self._size.y0,
            width=(entity.get('dimensions') or {}).get('width', 0) * self._scale,
            height=(entity.get('dimensions') or {} ).get('height', 0) * self._scale * paper_aspect,
            colour= self._to_matplotlib_colour(entity.get('colours'))
        )


    def _line(self, ax, x0, y0, width, height):
        pass

    def _circle(self, ax: Axes, x0: float, y0: float, width: float, height: float = None):
        ax.add_patch(
            Circle(
                xy=(x0, y0), radius=width
            )
        )



class EmptyCell(_BaseCell):

    def __init__(self, size: CanvasArea, scale: float, paper_size: Tuple[float, float]):
        super().__init__(size, scale, paper_size)

    def make(self, ax: Axes, content: str, line_width: float):
        self._make_border(ax, line_width, line_style='none')


class NoCell(_BaseCell):

    def __init__(self, size: CanvasArea, scale: float, paper_size: Tuple[float, float]):
        super().__init__(size, scale, paper_size)

    def make(self, ax: Axes, content: str, line_width: float):
        pass


class ImageCell(_BaseCell):

    def __init__(self, size: CanvasArea, scale: float, paper_size: Tuple[float, float],
                 h_align: HorizontalAlignment | None = None, v_align: VerticalAlignment | None = None,
                 v_padding: float = 0, h_padding: float = 0):
        super().__init__(size, scale, paper_size, h_align, v_align, h_padding, v_padding)

    def make(self, ax: Axes, content: str, line_width: float) -> None:
        self._make_border(ax, line_width)

        image = mpimg.imread(content)
        image_height_px, image_width_px = image.shape[:2]

        dpi = ax.figure.get_dpi()
        image_width = image_width_px / dpi / self._paper_size_in[0]
        image_height = image_height_px / dpi / self._paper_size_in[1]
        image_aspect = image_width / image_height if image_height else 1.0

        draw_height = self._size.height
        draw_width = draw_height * image_aspect

        center_x = self._size.x0 + self._size.width / 2
        center_y = self._size.y0 + self._size.height / 2

        extent = (
            center_x - draw_width / 2,
            center_x + draw_width / 2,
            center_y - draw_height / 2,
            center_y + draw_height / 2,
        )

        ax.imshow(
            image,
            extent=extent,
            transform=ax.transAxes,
            aspect="equal",
            zorder=3,
            clip_on=False
        )
