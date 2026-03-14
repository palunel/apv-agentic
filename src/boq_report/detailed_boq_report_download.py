import io

from autopv_logger.logger.loggable import logger
from autopv_projects import ProjectInformationResponse
from openpyxl.drawing.image import Image
from openpyxl.workbook import Workbook
from openpyxl.utils import get_column_letter

from src.boq_report.boq_report_download import BoqReportDownload
from src.constants import BOQ_LOGO, BOQ_ROW_HEIGHT, STANDARD_FONT_SIZE_BOLD, BLUE_FONT, YELLOW_FILL, BLUE_FILL, \
    GREY_FILL, DARK_GREY_FILL, BOQ_HEADER_HEIGHT, BOQ_COLUMN_WIDTH, STANDARD_FONT_SIZE, BOQ_SUBHEADING_WHITE_FONT, \
    CENTER_ALIGNMENT, CENTER_ALIGNMENT_WRAP_TEXT, DARK_YELLOW_FILL, WHITE_FONT_LARGE, MIDDLE_CENTER_ALIGNMENT, \
    LEFT_CENTER_ALIGNMENT, GREY_FONT_SMALL
from src.boq_report.boq_report import BoqReport


@logger
class DetailedBoqReportDownloadBuilder(BoqReportDownload):
    def __init__(self, build_config: dict, boq_model: BoqReport, version_tag: str, project_information: ProjectInformationResponse):
        super().__init__(build_config, boq_model, version_tag)
        self._architecture = build_config.get("site", {}).get("architecture")
        self._site_name = project_information.project_name

    def make(self):
        prepared_lines = self._prepare(self._boq_model)
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Facility"

        self._create_header_section(sheet)
        self._populate_header_section(sheet)
        self._format_header_section(sheet)

        buffer = io.BytesIO()

        self._populate_boq_sections(prepared_lines, sheet)
        self._format_boq_sections(sheet)
        self._format_indexing(sheet)
        self._align_cost_and_block_columns(sheet)
        self._format_special_numbers(self, sheet)

        sheet.sheet_view.zoomScale = 80
        workbook.save(buffer)
        return buffer

    def _prepare(self, model):
        lines = []
        for obj in model:
            header = {
                "description": obj.get("section").get("heading"),
                "index": obj.get("section").get("index")
            }
            lines.append(header)
            if "sections" in obj["section"]:
                subsections = obj.get("section").get("sections", "")
                if subsections:
                    lines.extend(self._prepare(subsections))
            elif "lines" in obj["section"]:
                lines.extend(line["line"] for line in obj["section"]["lines"])
        return lines

    def _create_header_section(self, sheet):
        sheet.insert_rows(0)
        sheet.insert_rows(1)
        sheet.insert_rows(2)
        sheet.insert_rows(3)
        sheet.insert_rows(4)

    def _populate_header_section(self, sheet):
        sheet['A1'].value = "PV ARRAY BILL OF QUANTITIES"
        sheet.column_dimensions['A'].width = 30
        sheet['A2'].value = "Client"
        sheet['B2'].value = self._build_config.get("project_details", {}).get("client")
        sheet['C1'].value = self._version_tag
        sheet['C2'].value = "Project"
        sheet['D2'].value = self._site_name
        sheet['A3'].value = "DC Capacity"
        sheet['B3'].value = f"{self._dc_power_actual:.1f}    kWdc"
        sheet['A4'].value = "AC Capacity"
        sheet['B4'].value = f"{self._ac_power_actual:.1f}    kWac"
        sheet['C3'].value = "Total Cost"
        sheet['D3'].value = "=SUMPRODUCT(F7:F115,G7:G115)"
        sheet['C4'].value = 'Capacity Cost'
        sheet['D4'].value = '=ROUND(D3/(LEFT(B3, FIND(" ", B3)-1)*1000), 3)'

        sheet['A5'].value = "ITEM"
        sheet['B5'].value = "STANDARD ACTIVITY"
        sheet['C5'].value = "Manufacturer"
        sheet['D5'].value = "Model"
        sheet['E3'].value = "$"
        sheet['E4'].value = "$/Wp"
        sheet['E5'].value = "Unit"
        sheet['F5'].value = "QTY"
        sheet['G5'].value = "Unit Cost"
        sheet['H5'].value = "Cost"

        block_ids = self._boq_model[0]['section']['lines'][0]['line']['blocks_quantities'].keys()
        for col_index, block_id in enumerate(sorted(block_ids, key=int), start=9):
            sheet.cell(row=5, column=col_index, value=f"BLK-{block_id}")

        self._place_logo(block_ids, sheet)

    def _format_header_section(self, sheet):
        for cell in sheet[1]:
            cell.fill = BLUE_FILL
            cell.font = WHITE_FONT_LARGE if cell.column == 1 else GREY_FONT_SMALL
            cell.alignment = CENTER_ALIGNMENT

        for row_index in range(2, 5):
            for cell in sheet[row_index]:
                cell.fill = DARK_GREY_FILL
                cell.font = BOQ_SUBHEADING_WHITE_FONT
                cell.alignment = CENTER_ALIGNMENT

        for cell in sheet[5]:
            cell.fill = DARK_YELLOW_FILL
            cell.font = BLUE_FONT
            cell.alignment = CENTER_ALIGNMENT_WRAP_TEXT

        sheet.column_dimensions.width = BOQ_COLUMN_WIDTH
        sheet.column_dimensions['B'].width = 80
        sheet.column_dimensions['C'].width = 25
        sheet.column_dimensions['D'].width = 30
        sheet.column_dimensions['F'].width = 15
        sheet.column_dimensions['G'].width = 15
        sheet.column_dimensions['H'].width = 15
        sheet.row_dimensions[1].height = BOQ_HEADER_HEIGHT
        sheet.row_dimensions[2].height = BOQ_ROW_HEIGHT
        sheet.row_dimensions[3].height = BOQ_ROW_HEIGHT
        sheet.row_dimensions[4].height = BOQ_ROW_HEIGHT
        sheet.row_dimensions[5].height = 57
        sheet.freeze_panes = 'A6'

    def _populate_boq_sections(self, prepared_lines, sheet):
        for number, line in enumerate(prepared_lines):
            index = line.get("index", "")
            description = line.get("description", "")
            manufacturer = line.get("manufacturer", "")
            model = line.get("model", "")
            unit = line.get("unit", "")
            quantity = line.get("quantity", "")

            blocks = []
            if "blocks_quantities" in line:
                blocks = [block_value for block_id, block_value in line.get("blocks_quantities").items()]

            sheet.append(
                [index, description, manufacturer, model, unit, quantity, "", ""] +
                blocks
            )

            self._format_standard_rows(index, number, sheet, line)

    def _format_boq_sections(self, sheet):
        for row_index, row in enumerate(
                sheet.iter_rows(min_row=6, max_row=sheet.max_row, min_col=1, max_col=sheet.max_column), start=6):
            for cell in row:
                cell.alignment = CENTER_ALIGNMENT_WRAP_TEXT

            sheet.row_dimensions[row_index].height = BOQ_ROW_HEIGHT

    def _format_indexing(self, sheet):
        for row_index, cell in enumerate(sheet['A'], start=1):
            if row_index >= 5:
                cell.alignment = MIDDLE_CENTER_ALIGNMENT

    def _align_cost_and_block_columns(self, sheet):
        for col_index in range(6, sheet.max_column + 1):
            for row_index in range(6, sheet.max_row + 1):
                cell = sheet.cell(row=row_index, column=col_index)
                cell.alignment = LEFT_CENTER_ALIGNMENT

    def _format_standard_rows(self, index, number, sheet, line):
        if len(index.split('.')) == 1:
            for cell in sheet[(number + 6)]:
                cell.fill = YELLOW_FILL
                cell.font = STANDARD_FONT_SIZE_BOLD
                if cell.column_letter == "H":
                    cell.value = ""
        if len(index.split('.')) == 2:
            for cell in sheet[(number + 6)]:
                cell.fill = DARK_GREY_FILL
                cell.font = BOQ_SUBHEADING_WHITE_FONT
                cell.alignment = LEFT_CENTER_ALIGNMENT
                if cell.column_letter == "H":
                    cell.value = ""
            if index.startswith(('1', '8')):
                for cell in sheet[(number + 6)]:
                    cell.fill = GREY_FILL
                    cell.font = STANDARD_FONT_SIZE
                    if cell.column_letter == "H":
                        cell.value = f"=F{cell.row}*G{cell.row}"
                        cell.alignment = MIDDLE_CENTER_ALIGNMENT

        if len(index.split('.')) == 3:
            for cell in sheet[(number + 6)]:
                cell.fill = GREY_FILL
                cell.font = STANDARD_FONT_SIZE
                if cell.column_letter == "H":
                    cell.value = f"=F{cell.row}*G{cell.row}"
                    cell.alignment = MIDDLE_CENTER_ALIGNMENT

    def _place_logo(self, block_ids, sheet):
        last_column = get_column_letter(len(block_ids) + 5)
        boq_logo = Image(BOQ_LOGO)
        boq_logo.height = 68.16
        boq_logo.width = 129.6
        sheet.add_image(boq_logo, f'{last_column}1')
