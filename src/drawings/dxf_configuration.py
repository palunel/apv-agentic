from dataclasses import dataclass
from enum import Enum

LOGO_PATH = "src/static/img/7SS032_AutoPVlogo_3-01.png"


class LayerTag(Enum):
    mvs = 'mvs'
    strings = 'strings'
    tables = 'pv_tables'
    trackers = 'trackers'
    substation = 'substation'
    piles = 'piles'
    junction_boxes = 'junction_boxes'
    block_border = 'block_border'
    cables = 'cables'
    kml_dev = 'kml_dev'
    input_groups = 'input_groups'
    kml_excl = 'kml_excl'
    kml_other = 'kml_other'
    version_tag = 'version_tag'


class ModelKeys(Enum):
    ac_cables = 'ac_cables'
    dc_cables = 'dc_cables'
    tables = 'tables'
    substation = 'substation'
    strings = 'strings'
    input_groups = 'input_groups'
    blocks = 'blocks'
    junction_boxes = 'junction_boxes'
    mvs = 'mvs'
    auto_layout = 'auto_layout.json'


class LayerName(Enum):
    pv_table_layer = 'APV - PV Tables'
    pv_tracker_layer = 'APV - Trackers'
    pv_string_main_layer = 'APV - PV Strings - Main'
    pv_string_alt_layer = 'APV - PV Strings - Alt'
    pv_string_layer = 'APV - PV Strings - '
    pile_layer = 'APV - Piles'
    junction_box_layer = 'APV - Junction Box'
    mvs_layer = 'APV - MVS'
    pcu_layer = 'APV - PCU'
    pts_layer = 'APV - PTS'
    trench_layer = 'APV - Trenches'
    cable_layer = 'APV - Cables'
    string_cable_layer = 'APV - DC String Cables'
    dc_jb_pcu_cable_layer = 'APV - DC Subarray Cables'
    ac_jb_cb_cable_lvac_layer = 'APV - LVac String Cables'
    ac_jb_pcu_cable_subarray_layer = 'APV - LVac Subarray Cables'
    ac_jb_pcu_cable_layer = 'APV - LVac String Cables'
    input_layer = 'APV - Input Groups'
    substation_layer = 'APV - Substation'
    block_boundary_layer = 'APV - Block'
    dev_area_layer = 'APV - Constraint - Dev Area'
    exclusion_layer = 'APV - Constraint - Exclusion'
    other_layer = 'APV - Constraint - Other'
    version_layer = 'APV - Version Tag'


class AttributeTag(Enum):
    block_id_tag = 'BLOCK_ID'
    min_boxes_tag = 'MIN_BOXES'
    pcu_corridor_tag = 'CORRIDOR'
    component_id_tag = 'ID'
    input_group_tag = 'INPUT_GROUP'
    tier_tag = 'TIER'
    orientation_tag = 'ORIENTATION'


@dataclass(frozen=True)
class ModelExtents:
    x_min: float
    y_min: float
    x_max: float
    y_max: float

    @property
    def width(self) -> float:
        return self.x_max - self.x_min

    @property
    def height(self) -> float:
        return self.y_max - self.y_min

    @property
    def center_x(self) -> float:
        return (self.x_min + self.x_max) / 2

    @property
    def center_y(self) -> float:
        return (self.y_min + self.y_max) / 2

    @property
    def aspect(self) -> float:
        return self.width / self.height if self.height else 1.0


@dataclass(frozen=True)
class CanvasArea:
    """Model units (eg mm)"""
    x0: float
    y0: float
    width: float
    height: float

    def __str__(self):
        return f'{self.__class__.__name__}: (x0: {self.x0}, y0: {self.y0}, width: {self.width}, height: {self.height})'

    @property
    def aspect(self) -> float:
        return self.width / self.height if self.height else 1

    @property
    def x1(self) -> float:
        return self.x0 + self.width

    @property
    def y1(self) -> float:
        return self.y0 + self.height


class FontWeight(Enum):
    NORMAL = 1
    BOLD = 2


@dataclass(frozen=True)
class DxfLineWeights:
    scaling: float = 0.2
    min_weight: float = 0.2

from enum import Enum


from ezdxf.colors import rgb2int


class DxfColoursCad(Enum):
    PV_TABLE = ((0, 255, 255), 2)
    TRACKER = ((0, 255, 255), 4)
    SUBSTATION = ((127, 255, 127), 70)
    PV_STRING = ((0, 0, 255), 5)
    STRING_CABLE = ((0, 255, 255), 4)
    AC_JB_CB_CABLE = ((128, 128, 128), 8)
    DC_JB_CB_CABLE = ((128, 128, 128), 8)
    AC_JB_PCU_CABLE = ((150, 5, 95), 9)
    PILE = ((255, 255, 255), 7)
    JUNCTION_BOX = ((255, 0, 0), 1)
    MVS = ((255, 0, 0), 1)
    TRENCH = ((255, 255, 255), 7)
    INPUT_GROUP = ((255, 255, 0), 2)
    BLOCK_BOUNDARY = ((255, 0, 255), 6)
    DEV_AREA = ((127, 255, 127), 70)
    EXCLUSION_AREA = ((255, 170, 170), 11)
    OTHER_AREA = ((0, 0, 0), 160)
    VERSION = ((128, 128, 128), 8)

    @property
    def rgb(self) -> tuple[int, int, int]:
        return self.value[0]

    @property
    def aci(self) -> int:
        return self.value[1]

    @property
    def true_colour(self) -> int:
        return rgb2int(self.rgb)


class DxfColoursPdf(Enum):
    PV_TABLE = ((0, 255, 255), 2)
    TRACKER = ((0, 255, 255), 4)
    SUBSTATION = ((127, 255, 127), 70)
    PV_STRING = ((0, 0, 255), 5)
    STRING_CABLE = ((0, 255, 255), 4)
    AC_JB_CB_CABLE = ((128, 128, 128), 8)
    DC_JB_CB_CABLE = ((128, 128, 128), 8)
    AC_JB_PCU_CABLE = ((150, 5, 95), 9)
    PILE = ((255, 255, 255), 7)
    JUNCTION_BOX = ((254, 98, 25), 30)
    INPUT_GROUP = ((255, 255, 0), 2)
    MVS = ((255, 0, 0), 1)
    BLOCK_BOUNDARY = ((255, 0, 255), 6)
    DEV_AREA = ((0, 255, 0), 3)
    EXCLUSION_AREA = ((255, 0, 0), 1)
    OTHER_AREA = ((0, 0, 0), 160)
    VERSION = ((128, 128, 128), 8)

    @property
    def rgb(self):
        return self.value[0]

    @property
    def aci(self):
        return self.value[1]

    @property
    def true_colour(self):
        return rgb2int(self.rgb)


class ConstraintType(Enum):
    DEV = 'dev'
    EXCLUSION = 'exclusion'
    OTHER = 'other'


class GeometryType(Enum):
    POLYGON = 'Polygon'
    LINESTRING = 'LineString'
    POINT = 'Point'


class PaperSizeInches(Enum):
    A4 = (11.69, 8.27)
    A3 = (16.54, 11.69)
    A2 = (23.39, 16.54)
    A1 = (33.11, 23.39)
    A0 = (46.81, 33.11)
    US_letter = (11, 8.5)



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
