from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional

from src.constants import Architecture
from src.drawings.dxf_configuration import FontWeight

V_PADDING = 0.0025
H_PADDING = 0.0025
REL_TABLE_WIDTH = .95

TitleRowItem = dict[str, Any]
TitleRow = list[TitleRowItem]
TitleSection = list[TitleRow]
TitleSectionContent = list[dict[str, Any]]

State = dict[str, Any]
BuildModel = dict[str, Any]


class HorizontalAlignment(Enum):
    LEFT = 1
    CENTRE = 2
    RIGHT = 3


class CellType(Enum):
    TITLE_NAME = 1
    TITLE_VALUE = 2
    ITEM_NAME = 3
    ITEM_VALUE = 4
    ITEM_VALUE_LEFT = 5
    TABLE_ITEM_NAME = 6
    TABLE_ITEM_VALUE = 7
    IMAGE = 8
    HEADING = 9
    SEPERATOR = 10
    TITLE_LARGE = 11
    LEGEND_SYMBOL = 12
    LEGEND_NAME = 13
    NONE = 14


@dataclass
class CellSpec:
    value: str
    cell_type: CellType


@dataclass
class RowSpec:
    tag: str
    architectures: list[Architecture]
    cells: list[CellSpec]

    def resolve(self, architecture: Architecture) -> list[CellSpec] | None:
        if architecture in self.architectures:
            return self.cells
        return None


class VerticalAlignment(Enum):
    TOP = 1
    CENTRE = 2
    BOTTOM = 3


CELL_CONFIG = {
    CellType.HEADING: {
        'content': {
            'h_align': HorizontalAlignment.LEFT,
            'v_align': VerticalAlignment.CENTRE,
            'font_size': 9,
            'font_colour': 'white',
            'font_weight': FontWeight.BOLD,
            'fill': True,
            'face_colour': '#344949',
            'edge_colour': 'black',
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0,
            'height': 8,
            'line_width': 0.7
        }
    },
    CellType.TITLE_LARGE: {
        'content': {
            'h_align': HorizontalAlignment.CENTRE,
            'v_align': VerticalAlignment.CENTRE,
            'font_size': 14,
            'font_colour': 'black',
            'font_weight': FontWeight.BOLD,
            'fill': False,
            'face_colour': '#344949',
            'edge_colour': 'black',
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0,
            'height': 10,
            'line_width': 0.7
        }
    },
    CellType.TITLE_NAME: {
        'content': {
            'h_align': HorizontalAlignment.CENTRE,
            'v_align': VerticalAlignment.CENTRE,
            'font_size': 11,
            'font_colour': 'white',
            'font_weight': FontWeight.BOLD,
            'fill': True,
            'face_colour': '#344949',
            'edge_colour': 'black',
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0,
            'height': 8,
            'line_width': 0.7
        }
    },
    CellType.TITLE_VALUE: {
        'content': {
            'h_align': HorizontalAlignment.CENTRE,
            'v_align': VerticalAlignment.CENTRE,
            'font_size': 11,
            'font_colour': 'black',
            'font_weight': FontWeight.NORMAL,
            'fill': False,
            'face_colour': '#344949',
            'edge_colour': 'black',
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0,
            'height': 8,
            'line_width': 0.7
        }
    },
    CellType.ITEM_NAME: {
        'content': {
            'h_align': HorizontalAlignment.CENTRE,
            'v_align': VerticalAlignment.CENTRE,
            'font_size': 9,
            'font_colour': 'white',
            'font_weight': FontWeight.NORMAL,
            'fill': True,
            'face_colour': '#344949',
            'edge_colour': 'black',
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0,
            'height': 7,
            'line_width': 0.5
        }
    },
    CellType.ITEM_VALUE: {
        'content': {
            'h_align': HorizontalAlignment.CENTRE,
            'v_align': VerticalAlignment.CENTRE,
            'font_size': 9,
            'font_colour': 'black',
            'font_weight': FontWeight.BOLD,
            'fill': False,
            'face_colour': '#344949',
            'edge_colour': 'black',
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0,
            'height': 7,
            'line_width': 0.5
        }
    },
    CellType.ITEM_VALUE_LEFT: {
        'content': {
            'h_align': HorizontalAlignment.LEFT,
            'v_align': VerticalAlignment.CENTRE,
            'font_size': 9,
            'font_colour': 'black',
            'font_weight': FontWeight.BOLD,
            'fill': False,
            'face_colour': '#344949',
            'edge_colour': 'black',
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0,
            'height': 7,
            'line_width': 0.5
        }
    },
    CellType.TABLE_ITEM_VALUE: {
        'content': {
            'h_align': HorizontalAlignment.CENTRE,
            'v_align': VerticalAlignment.CENTRE,
            'font_size': 8,
            'font_colour': 'black',
            'font_weight': FontWeight.BOLD,
            'fill': False,
            'face_colour': '#344949',
            'edge_colour': 'black',
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0.42,
            'height': 7,
            'line_width': 0.5
        }
    },
    CellType.TABLE_ITEM_NAME: {
        'content': {
            'h_align': HorizontalAlignment.LEFT,
            'v_align': VerticalAlignment.CENTRE,
            'font_size': 8,
            'font_colour': 'black',
            'font_weight': FontWeight.BOLD,
            'fill': False,
            'face_colour': '#344949',
            'edge_colour': 'black',
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0.58,
            'height': 7,
            'line_width': 0.5
        }
    },
    CellType.IMAGE: {
        'content': {
            'h_align': HorizontalAlignment.CENTRE,
            'v_align': VerticalAlignment.CENTRE,
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0,
            'height': 20,
            'line_width': 0.5
        }
    },
    CellType.SEPERATOR: {
        'content': {},
        'cell': {
            'fraction': 0,
            'height': 5,
            'line_width': 0
        }
    },
    CellType.LEGEND_NAME: {
        'content': {
            'h_align': HorizontalAlignment.LEFT,
            'v_align': VerticalAlignment.CENTRE,
            'font_size': 8,
            'font_colour': 'black',
            'font_weight': FontWeight.BOLD,
            'fill': False,
            'face_colour': '#344949',
            'edge_colour': 'black',
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0.7,
            'height': 7,
            'line_width': 0
        }
    },
    CellType.LEGEND_SYMBOL: {
        'content': {
            'h_align': HorizontalAlignment.CENTRE,
            'v_align': VerticalAlignment.CENTRE,
            'h_padding': H_PADDING,
            'v_padding': V_PADDING,
        },
        'cell': {
            'fraction': 0.3,
            'height': 30,
            'line_width': 0
        }
    },
    CellType.NONE: {
        'content': {},
        'cell': {
            'fraction': 0,
            'height': 0,
            'line_width': 0
        }
    }
}


@dataclass
class Dimension:
    width: float
    height: float
    thickness: Optional[float] = 0

@dataclass
class LegendSymbol:
    name: str
    dimensions:Dimension
    colours: dict[str, Any]


@dataclass(frozen=True)
class IsoBorderDimensions:
    margin_left: float = 20
    margin: float = 10
    thickness: float = 0.7
    grid_width: float = 5
    grid_thickness: float = 0.35


@dataclass(frozen=True)
class TitleBlockDimensions:
    width: float = 140
    height: float = 18.0
    padding: float = 3.0
    text_height: float = 3.5
