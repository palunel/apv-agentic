from dataclasses import dataclass
from string import ascii_uppercase
from typing import Callable

from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from src.constants import MM_PER_INCH
from src.drawings.title_block.title_block_configuration import IsoBorderDimensions
from src.utils.converters import mm_to_points


def _letters(count: int) -> list[str]:
    letters: list[str] = []
    for char in ascii_uppercase:
        if char in {"I", "O"}:
            continue
        letters.append(char)
        if len(letters) == count:
            break
    return letters


def _boundaries_from_center(total_mm: float, step_mm: float) -> list[float]:
    """Zone boundaries symmetric about sheet centre, including 0 and total."""
    center = total_mm / 2.0
    kmax = int((max(center, total_mm - center) // step_mm) + 2)
    boundaries = {0.0, total_mm}
    for k in range(-kmax, kmax + 1):
        x = center + k * step_mm
        if 0.0 < x < total_mm:
            boundaries.add(x)
    return sorted(boundaries)


def _clip_segments(boundaries: list[float], lo: float, hi: float) -> list[tuple[float, float]]:
    """Convert boundaries to segments and clip them to [lo, hi]."""
    out: list[tuple[float, float]] = []
    for i in range(len(boundaries) - 1):
        a, b = boundaries[i], boundaries[i + 1]
        if b <= lo or a >= hi:
            continue
        out.append((max(a, lo), min(b, hi)))
    return out


def _iter_positions_in_range(boundaries: list[float], lo: float, hi: float):
    for p in boundaries:
        if lo <= p <= hi:
            yield p


def _line_kwargs(linewidth_pt: float, color: str, zorder: int) -> dict:
    return dict(linewidth=linewidth_pt, color=color, zorder=zorder)


def _text_kwargs(fontsize_pt: float, color: str, zorder: int) -> dict:
    return dict(fontsize=fontsize_pt, color=color, zorder=zorder, ha="center", va="center")


@dataclass(frozen=True)
class _FrameDimensions:
    left: float
    right: float
    bottom: float
    top: float


@dataclass(frozen=True)
class _GridGeometry:
    width_mm: float
    height_mm: float
    frame: _FrameDimensions
    outer: _FrameDimensions
    label_sides: tuple[bool, bool, bool, bool]  # (top, right, bottom, left)

    @property
    def fx(self) -> Callable[[float], float]:
        return lambda x_mm: x_mm / self.width_mm

    @property
    def fy(self) -> Callable[[float], float]:
        return lambda y_mm: y_mm / self.height_mm

    @property
    def top_label_y(self) -> float:
        return self.frame.top + (self.outer.top - self.frame.top) / 2.0

    @property
    def bottom_label_y(self) -> float:
        return self.outer.bottom + (self.frame.bottom - self.outer.bottom) / 2.0

    @property
    def right_label_x(self) -> float:
        return self.frame.right + (self.outer.right - self.frame.right) / 2.0

    @property
    def left_label_x(self) -> float:
        return self.outer.left + (self.frame.left - self.outer.left) / 2.0


@dataclass(frozen=True)
class IsoBorder:
    left_margin: float = 20.0
    other_margin: float = 10.0
    color: str = "black"
    z_order: int = 1000

    def add_to_figure(self, fig, ax, paper_size_in: tuple[float, float]) -> Rectangle:
        """
        Draw ISO border frame. Returns the inner frame Rectangle.
        """
        fig.set_size_inches(w=paper_size_in[0], h=paper_size_in[1])

        width_mm = paper_size_in[0] * MM_PER_INCH
        height_mm = paper_size_in[1] * MM_PER_INCH

        outer = self._make_grid_border(fig, width_mm, height_mm)
        ax.add_patch(outer)

        inner = self._make_frame_border(fig, width_mm, height_mm)
        ax.add_patch(inner)
        return inner

    def drawing_area_fraction(self, paper_size_in: tuple[float, float]) -> tuple[float, float, float, float]:
        """
        Returns (x0, y0, width, height) of the usable drawing area inside the frame in figure-fraction coords.
        """
        width_in, height_in = paper_size_in
        width = width_in * MM_PER_INCH
        height= height_in * MM_PER_INCH

        x0 = self.left_margin / width
        y0 = self.other_margin / height
        width = 1.0 - (self.left_margin + self.other_margin) / width
        height = 1.0 - (2.0 * self.other_margin) / height
        return x0, y0, width, height

    def _make_grid_border(self, fig, width_mm: float, height_mm: float) -> Rectangle:
        b = IsoBorderDimensions()
        x0 = (b.margin_left - b.grid_width) / width_mm
        y0 = (b.margin - b.grid_width) / height_mm
        width = 1 - (b.margin_left + b.margin - 2 * b.grid_width) / width_mm
        height = 1 - 2 * (b.margin - b.grid_width) / height_mm

        return Rectangle(
            (x0, y0),
            width,
            height,
            transform=fig.transFigure,
            fill=False,
            linewidth=mm_to_points(b.grid_thickness),
            edgecolor=self.color,
            zorder=self.z_order,
        )

    def _make_frame_border(self, fig, width_mm: float, height_mm: float) -> Rectangle:
        b = IsoBorderDimensions()
        x0 = b.margin_left / width_mm
        y0 = b.margin / height_mm
        width = 1 - (b.margin_left + b.margin) / width_mm
        height = 1 - (2 * b.margin) / height_mm

        return Rectangle(
            (x0, y0),
            width,
            height,
            transform=fig.transFigure,
            fill=False,
            linewidth=mm_to_points(b.thickness),
            edgecolor=self.color,
            zorder=self.z_order,
        )



@dataclass(frozen=True)
class IsoReferenceGrid:
    field_mm: float = 50.0
    text_height_mm: float = 3.5
    grid_line_mm: float = 0.35
    color: str = "black"
    z_order: int = 1100
    a4_tolerance_mm: float = 1.0  # allow small float/rounding differences

    def add_to_figure(self, fig, paper_size_in: tuple[float, float]) -> None:
        geom = self._compute_geometry(paper_size_in)
        boundary_x, boundary_y = self._compute_boundaries(geom.width_mm, geom.height_mm)
        x_zones, y_zones = self._zones_intersecting_frame(boundary_x, boundary_y, geom.frame)

        self._draw_ticks(fig, geom, boundary_x, boundary_y)
        self._draw_zone_labels(fig, geom, x_zones, y_zones)

    def _is_a4(self, width_mm: float, height_mm: float) -> bool:
        def close(a: float, b: float) -> bool:
            return abs(a - b) <= self.a4_tolerance_mm

        return (close(width_mm, 210.0) and close(height_mm, 297.0)) or (close(width_mm, 297.0) and close(height_mm, 210.0))

    def _compute_geometry(self, paper_size_in: tuple[float, float]) -> _GridGeometry:
        width_in, height_in = paper_size_in
        width_mm = width_in * MM_PER_INCH
        height_mm = height_in * MM_PER_INCH

        border = IsoBorderDimensions()
        frame = _FrameDimensions(
            left=border.margin_left,
            right=width_mm - border.margin,
            bottom=border.margin,
            top=height_mm - border.margin,
        )
        outer = _FrameDimensions(
            left=frame.left - border.grid_width,
            right=frame.right + border.grid_width,
            bottom=frame.bottom - border.grid_width,
            top=frame.top + border.grid_width,
        )

        is_a4 = self._is_a4(width_mm, height_mm)
        label_top = True
        label_right = True
        label_bottom = not is_a4
        label_left = not is_a4

        return _GridGeometry(
            width_mm=width_mm,
            height_mm=height_mm,
            frame=frame,
            outer=outer,
            label_sides=(label_top, label_right, label_bottom, label_left),
        )

    def _compute_boundaries(self, width_mm: float, height_mm: float) -> tuple[list[float], list[float]]:
        return (
            _boundaries_from_center(width_mm, self.field_mm),
            _boundaries_from_center(height_mm, self.field_mm),
        )

    def _zones_intersecting_frame(
            self,
            bx: list[float],
            by: list[float],
            frame: _FrameDimensions,
    ) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
        return (
            _clip_segments(bx, frame.left, frame.right),
            _clip_segments(by, frame.bottom, frame.top),
        )

    def _draw_ticks(self, fig, geom: _GridGeometry, boundary_x: list[float], boundary_y: list[float]) -> None:
        label_top, label_right, label_bottom, label_left = geom.label_sides
        lw_grid_point = mm_to_points(self.grid_line_mm)

        top_y0, top_y1 = geom.frame.top, geom.outer.top
        bottom_y0, bottom_y1 = geom.outer.bottom, geom.frame.bottom
        right_x0, right_x1 = geom.frame.right, geom.outer.right
        left_x0, left_x1 = geom.outer.left, geom.frame.left

        for x_mm in _iter_positions_in_range(boundary_x, geom.frame.left, geom.frame.right):
            if label_top and top_y1 > top_y0:
                fig.add_artist(Line2D(
                    [geom.fx(x_mm), geom.fx(x_mm)],
                    [geom.fy(top_y0), geom.fy(top_y1)],
                    transform=fig.transFigure,
                    **_line_kwargs(lw_grid_point, self.color, self.z_order),
                ))
            if label_bottom and bottom_y1 > bottom_y0:
                fig.add_artist(Line2D(
                    [geom.fx(x_mm), geom.fx(x_mm)],
                    [geom.fy(bottom_y0), geom.fy(bottom_y1)],
                    transform=fig.transFigure,
                    **_line_kwargs(lw_grid_point, self.color, self.z_order),
                ))

        for y_mm in _iter_positions_in_range(boundary_y, geom.frame.bottom, geom.frame.top):
            if label_right and right_x1 > right_x0:
                fig.add_artist(Line2D(
                    [geom.fx(right_x0), geom.fx(right_x1)],
                    [geom.fy(y_mm), geom.fy(y_mm)],
                    transform=fig.transFigure,
                    **_line_kwargs(lw_grid_point, self.color, self.z_order),
                ))
            if label_left and left_x1 > left_x0:
                fig.add_artist(Line2D(
                    [geom.fx(left_x0), geom.fx(left_x1)],
                    [geom.fy(y_mm), geom.fy(y_mm)],
                    transform=fig.transFigure,
                    **_line_kwargs(lw_grid_point, self.color, self.z_order),
                ))

    def _draw_zone_labels(
            self,fig,geom: _GridGeometry,x_zones: list[tuple[float, float]],y_zones: list[tuple[float, float]]
    ) -> None:
        label_top, label_right, label_bottom, label_left = geom.label_sides
        fontsize_pt = mm_to_points(self.text_height_mm)
        text_kwargs = _text_kwargs(fontsize_pt, self.color, self.z_order)

        for index, (x0, x1) in enumerate(x_zones, start=1):
            xm = (x0 + x1) / 2.0
            if label_top:
                fig.text(geom.fx(xm), geom.fy(geom.top_label_y), str(index), transform=fig.transFigure, **text_kwargs)
            if label_bottom:
                fig.text(geom.fx(xm), geom.fy(geom.bottom_label_y), str(index), transform=fig.transFigure, **text_kwargs)

        y_topdown = list(reversed(y_zones))
        letters = _letters(len(y_topdown))

        for ch, (y0, y1) in zip(letters, y_topdown, strict=True):
            ym = (y0 + y1) / 2.0
            if label_right:
                fig.text(geom.fx(geom.right_label_x), geom.fy(ym), ch, transform=fig.transFigure, **text_kwargs)
            if label_left:
                fig.text(geom.fx(geom.left_label_x), geom.fy(ym), ch, transform=fig.transFigure, **text_kwargs)

