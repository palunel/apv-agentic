from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment
from reportlab.lib.colors import white, black, HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import TableStyle

# Report names
class ReportType:
    def __init__(self, name: str, extension: str):
        self.name = name
        self.extension = extension

@dataclass
class ReportNames:
    boq: ReportType = ReportType("BoQ", ".xlsx")
    concept_boq: ReportType = ReportType("BoQ (concept)", ".xlsx")
    dxf: ReportType = ReportType("Layout", ".dxf")
    auto_layout: ReportType = ReportType("Layout (concept)", ".dxf")
    ga_detailed_drawing_dxf: ReportType = ReportType('Detailed General Arrangement', '.dxf')
    ga_concept_drawing_dxf: ReportType = ReportType('Concept General Arrangement', '.dxf')
    ga_detailed_drawing_pdf: ReportType = ReportType('Concept General Arrangement', '.pdf')
    ga_concept_drawing_pdf: ReportType = ReportType('Concept General Arrangement', '.pdf')
    ac_cable_schedule: ReportType = ReportType("AC cable schedule", ".xlsx")
    dc_cable_schedule: ReportType = ReportType("DC cable schedule", ".xlsx")
    jb_schedule: ReportType = ReportType("Junction box schedule", ".xlsx")
    wkt_schedule: ReportType = ReportType("WKT schedule", ".csv")
    design_summary: ReportType = ReportType("Summary", ".pdf")
    concept_yield: ReportType = ReportType("Energy yield (concept)", ".pdf")
    detailed_yield: ReportType = ReportType("Energy yield", ".pdf")
    concept_yield_hourly: ReportType = ReportType("Energy yield hourly (concept)", ".csv")
    detailed_yield_hourly: ReportType = ReportType("Energy yield hourly", ".csv")
    pvsyst_export: ReportType = ReportType("PVsyst export", ".pvc")


# PDF Constants
styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name='tableHeading',
        parent=styles['Normal'],
        textColor=white,
        textTransform='uppercase'
    )
)
styles.add(
    ParagraphStyle(
        name='tableSubheading',
        parent=styles['Normal'],
        textColor=white,
    )
)

BASE_DIR = Path(__file__).resolve().parent

front_logo = BASE_DIR / "static" / "img" / "7secondsolar-logo-front.png"
back_logo = BASE_DIR / "static" / "img" / "7secondsolar-logo-back.png"

multi_column = TableStyle([
    ('TEXTCOLOR', (0, 0), (-1, 0), white),
    ('TEXTTRANSFORM', (0, 0), (-1, 0), 'uppercase'),
    ('INNERGRID', (0, 0), (-1, -1), 0.25, black),
    ('BOX', (0, 0), (-1, -1), 0.25, black),
    ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2E4A49')),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), (HexColor('#CEE1E0'), white)),
    ('ROUNDEDCORNERS', [2, 2, 2, 2]),
])

single_column = TableStyle([
    ('INNERGRID', (0, 0), (-1, -1), 0.25, black),
    ('BOX', (0, 0), (-1, -1), 0.25, black),
    ('ROWBACKGROUNDS', (0, 0), (-1, -1), (HexColor('#CEE1E0'), white))
])

multi_column_span_row = TableStyle([
    ('SPAN', (0, 0), (0, 0)),
    ('SPAN', (1, 0), (4, 0)),
    ('SPAN', (0, 1), (4, 1)),
    ('INNERGRID', (0, 0), (-1, -1), 0.25, black),
    ('BOX', (0, 0), (-1, -1), 0.25, black),
    ('BACKGROUND', (0, 0), (0, 0), HexColor('#CEE1E0')),
    ('BACKGROUND', (1, 0), (4, 0), white)
])

pv_geometry = TableStyle([
    ('INNERGRID', (0, 0), (-1, -1), 0.25, black),
    ('BOX', (0, 0), (-1, -1), 0.25, black),
    ('BACKGROUND', (0, 0), (2, 0), HexColor('#CEE1E0')),
    ('ALIGN', (0, 1), (2, 2), 'CENTER'),
    ('BACKGROUND', (0, 2), (2, 2), HexColor('#F2F2F3')),
    ('BACKGROUND', (0, 3), (2, 3), HexColor('#CEE1E0')),
    ('ALIGN', (0, 4), (2, 5), 'CENTER'),
    ('BACKGROUND', (0, 5), (2, 5), HexColor('#F2F2F3'))
])

highlight_subheadings = TableStyle([
    ('INNERGRID', (0, 0), (-1, -1), 0.25, black),
    ('BOX', (0, 0), (-1, -1), 0.25, black),
    ('BACKGROUND', (0, 0), (-1, -1), white),
    ('BACKGROUND', (0, 0), (1, 0), HexColor('#2E4A49')),
    ('BACKGROUND', (0, 1), (1, 1), HexColor('#CEE1E0')),
    ('BACKGROUND', (0, 6), (1, 6), HexColor('#CEE1E0')),
    ('BACKGROUND', (0, 11), (1, 11), HexColor('#CEE1E0')),
])

subheadings = ["Sub Heading"]

# Design Report Constants

architecture_sections = {
    "001": {
        "general": "General",
        "dc": "DC",
        "dc_string_cables": "DC String Cables",
        "dc_sub_array_cables": "DC Sub Array Cables",
    },
    "010": {
        "general": "General",
        "dc_string_cables": "DC String Cables",
        "lv_ac_string_cables": "LVac String Cables",
    },
    "100": {
        "general": "General",
        "dc_string_cables": "DC String Cables",
        "lv_ac": "LVac",
        "lv_ac_string_cables": "LVac String Cables",
        "lv_ac_sub_array_cables": "LVac Sub Array Cables",
    }
}

pv_array_sections = {
    "pv_modules": "PV Modules",
    "pv_trackers": "PV Trackers"
}

MODULE = 'module'
TRACKER = 'tracker'


# SCHEDULE Constants

class Architecture(Enum):
    DCDC = '001'
    DCAC = '010'
    DCACAC = '100'


class CableTags(str, Enum):
    STRING_CABLE = 'string_cable'
    DC_JB_PCU_CABLE = 'dc_jb_pcu_cable'
    AC_JB_PCU_CABLE = 'ac_jb_pcu_cable'
    AC_JB_CB_CABLE = 'ac_jb_cb_cable'


class ScheduleTitles(Enum):
    AC_CABLE_SCHEDULE = "AC Cable Schedule"
    DC_CABLE_SCHEDULE = "DC Cable Schedule"
    JB_SCHEDULE = "Junction Box Schedule"


class DcCableScheduleSheetReferences(Enum):
    dc_string_cable = "DC String Cable"
    dc_subarray_cable = "DC Sub-Array Cable"


class AcCableScheduleSheetReferences(Enum):
    ac_string_cable = "AC String Cable"
    ac_subarray_cable = "AC Sub-Array Cable"


class JunctionBoxScheduleSheetReferences(Enum):
    string_inverter = 'String Inverter'
    dc_combiner_box = 'DC Combiner Box'
    ac_combiner_box = 'AC Combiner Box'
    pcu = 'PCU'
    pts = 'PTS'


DC_SCHEDULE_TEMPLATES = {"001": "src/templates/schedules/{version_tag}/dc_cable_schedule_DcDc.yml",
                         "010": "src/templates/schedules/{version_tag}/dc_cable_schedule_DcAc_DcAcAc.yml",
                         "100": "src/templates/schedules/{version_tag}/dc_cable_schedule_DcAc_DcAcAc.yml"}

AC_SCHEDULE_TEMPLATES = {"010": "src/templates/schedules/{version_tag}/ac_cable_schedule_DcAc.yml",
                         "100": "src/templates/schedules/{version_tag}/ac_cable_schedule_DcAcAc.yml"}

JB_SCHEDULE_TEMPLATES = {"001": "src/templates/schedules/{version_tag}/junction_box_schedule_DcDc.yml",
                         "010": "src/templates/schedules/{version_tag}/junction_box_schedule_DcAc.yml",
                         "100": "src/templates/schedules/{version_tag}/junction_box_schedule_DcAcAc.yml"}

SCHEDULE_CELL_REF = 'B4'
SCHEDULE_HEADER_HEIGHT = 40
SCHEDULE_COLUMN_WIDTH = 45

WHITE_FONT = Font(color="FFFFFF", size=14, name="Arial")
THIN_WHITE_SIDE = openpyxl.styles.Side(color="FFFFFF", border_style='thin')
THIN_BLACK_SIDE = openpyxl.styles.Side(color="000000", border_style='thin')

WHITE_BORDER = openpyxl.styles.borders.Border(left=THIN_WHITE_SIDE, right=THIN_WHITE_SIDE,
                                              top=THIN_WHITE_SIDE, bottom=THIN_WHITE_SIDE)
BLACK_BORDER = openpyxl.styles.borders.Border(left=THIN_BLACK_SIDE, right=THIN_BLACK_SIDE,
                                              top=THIN_BLACK_SIDE, bottom=THIN_BLACK_SIDE)

# BOQ Constants

BOQ_TEMPLATES = {'detailed': {"001": "src/templates/boq/t1.0.0/boq_DcDc.yml",
                              "010": "src/templates/boq/t1.0.0/boq_DcAc.yml",
                              "100": "src/templates/boq/t1.0.0/boq_DcAcAc.yml"},
                 'concept': {"001": "src/templates/boq/t1.0.0/concept_boq_DcDc.yml",
                             "010": "src/templates/boq/t1.0.0/concept_boq_DcAc.yml",
                             "100": "src/templates/boq/t1.0.0/concept_boq_DcAcAc.yml"}}

BOQ_LOGO = "src/static/img/autopv_logo.png"

BOQ_HEADER_HEIGHT = 50
BOQ_ROW_HEIGHT = 32
BOQ_COLUMN_WIDTH = 45

BOQ_SUBHEADING_WHITE_FONT = Font(color="FFFFFF", size=14, name="Arial", bold=True)
STANDARD_FONT_SIZE_BOLD = Font(size=14, name="Arial", bold=True)

CENTER_ALIGNMENT_WRAP_TEXT = Alignment(vertical='center', wrap_text=True)
CENTER_ALIGNMENT = Alignment(vertical='center')
MIDDLE_CENTER_ALIGNMENT = Alignment(horizontal='center', vertical='center')
LEFT_CENTER_ALIGNMENT = Alignment(horizontal='left', vertical='center')
RIGHT_BOTTOM_ALIGNMENT = Alignment(horizontal='right', vertical='bottom')

# Common Excel Constants

STANDARD_FONT_SIZE = Font(size=12, name="Arial")
WHITE_FONT_LARGE = Font(color="FFFFFF", size=22, name="Arial")
GREY_FONT_SMALL = Font(color="D3D3D3", size=12, name="Arial")
BLUE_FONT = Font(color="2e4a49", size=14, name="Arial", bold=True)

BLUE_FILL = PatternFill(start_color="2e4a49", end_color="2e4a49", fill_type="solid")
YELLOW_FILL = PatternFill(start_color="fada00", end_color="fada00", fill_type="solid")
DARK_YELLOW_FILL = PatternFill(start_color="FFFCC509", end_color="FFFCC509", fill_type="solid")
GREY_FILL = PatternFill(start_color="f2f2f2", end_color="f2f2f2", fill_type="solid")
DARK_GREY_FILL = PatternFill(start_color="FF819191", end_color="FF819191", fill_type="solid")

# Yield Download Constants
CENTRAL_ARCH = '001'
STRING_ARCH = '010'
STRING_PLUS_ARCH = '100'


class EnergyYield(Enum):
    CONCEPT = 'concept_yield'
    DETAILED = 'detailed_yield'

class EnergyYieldHourly(Enum):
    CONCEPT = 'concept_yield_hourly'
    DETAILED = 'detailed_yield_hourly'


class DesignType(Enum):
    CONCEPT = 'concept'
    DETAILED = 'detailed'

YIELD_TEMPLATE = "src/templates/yield/t1.0.0/yield.yml"
YIELD_HOURLY_TEMPLATE = "src/templates/yield/t1.0.0/yield_hourly.yml"

COLUMN_HEADINGS = [['PARAMETER', 'VALUE']]
MARGIN = 72
COLUMN_WIDTH = ((A4[0] - MARGIN * 2) / 2)
MULTI_COLUMN_WIDTH = COLUMN_WIDTH / 5
ALT_COLUMN_WIDTH = [COLUMN_WIDTH * 1 / 4, COLUMN_WIDTH * 3 / 4, COLUMN_WIDTH * 1 / 4, COLUMN_WIDTH * 3 / 4]
CENTRE = 'CENTER'
months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
MULTI_TRACKER_KEY = 'multi-tracker'

open_multi_column = TableStyle([
    ('ROUNDEDCORNERS', [2, 2, 2, 2]),
    ('BOX', (0, 0), (-1, -1), 0.25, black),
    ('BACKGROUND', (0, 0), (-1, -1), HexColor('#CEE1E0'))
])

multi_column_yield = TableStyle([
    ('INNERGRID', (0, 0), (-1, -1), 0.25, black),
    ('BOX', (0, 0), (-1, -1), 0.25, black),
    ('BACKGROUND', (0, 0), (-1, 1), HexColor('#2E4A49')),
    ('TEXTCOLOR', (0, 0), (-1, 1), white),
    ('BACKGROUND', (0, 0), (0, -1), HexColor('#2E4A49')),
    ('TEXTCOLOR', (0, 0), (0, -1), white),
    ('BACKGROUND', (1, -1), (-1, -1), HexColor('#FCC509')),
    ('ROWBACKGROUNDS', (1, 2), (-1, -2), (HexColor('#CEE1E0'), white)),
    ('ROUNDEDCORNERS', [2, 2, 2, 2]),
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
])

waterfall_layout = {
    'orientation': "h",
    'textposition': "outside",
    'connector': {"mode": "between", "line": {"width": 4, "color": "rgb(0, 0, 0)", "dash": "solid"}},
    'increasing': {"marker": {"color": "#FCC509"}},
    'decreasing': {"marker": {"color": "#2e4a49"}},
    'totals': {"marker": {"color": "#FCC509"}}
}

AUTOPV_LOGO_PATH = 'src/static/img/autopv_logo.png'

EAST_WEST = 'EW'
NORTH_SOUTH = 'NS'

SINGLE_ROW = "Single-Row"
DUAL_ROW = "Dual-Row"

COLLADA_XSD_PATH = "src/pvsyst/schemas/collada_schema_1_5.xsd"
PV_COLLADA_XSD_PATH = "src/pvsyst/schemas/pvcollada_schema_0.1.xsd"
CAD_FONT_NORMAL = "src/static/fonts/LiberationSans-Regular.ttf"
CAD_FONT_BOLD = "src/static/fonts/LiberationSans-Bold.ttf"

# DXF PDF Report
MM_PER_INCH = 25.4
POINTS_PER_INCH = 72
DPI = 300

# DXF Report

class DxfColours(Enum):
    PV_TABLE_COLOUR = 7
    PV_STRING_COLOUR = 3
    SUBSTATION_COLOUR = 2
    PILE_COLOUR = 7
    JUNCTION_BOX_COLOUR = 1
    MVS_COLOUR = 1
    TRENCH_COLOUR = 7
    INPUT_GROUP_COLOUR = 2
    BLOCK_BOUNDARY_COLOUR = 6
    DEV_AREA_COLOUR = 70
    EXCLUSION_COLOUR = 11
    OTHER_COLOUR = 160
    VERSION_COLOUR = 8

class ConstraintType(Enum):
    DEV = 'dev'
    EXCLUSION = 'exclusion'
    OTHER = 'other'

class GeometryType(Enum):
    POLYGON = 'Polygon'
    LINESTRING = 'LineString'
    POINT = 'Point'