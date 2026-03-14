import re
import os

from string import ascii_uppercase as alphabet
import openpyxl
from openpyxl.styles import numbers, Alignment
from openpyxl.drawing.image import Image

from src.constants import SCHEDULE_HEADER_HEIGHT, SCHEDULE_COLUMN_WIDTH, BLACK_BORDER, BLUE_FILL, \
    STANDARD_FONT_SIZE, WHITE_BORDER, WHITE_FONT, GREY_FILL, BLUE_FONT, WHITE_FONT_LARGE, YELLOW_FILL, AUTOPV_LOGO_PATH, \
    GREY_FONT_SMALL, RIGHT_BOTTOM_ALIGNMENT


class ScheduleReportBuilder:
    def __init__(self, run_definition):
        self._build_catalogue = run_definition["build_catalogue"]
        self._build_config = run_definition["build_config"]

    def _activate_sheet(self, workbook, sheet_number, sheet_ref):
        if sheet_number == 0:
            sheet = workbook.active
            sheet.title = sheet_ref.value
            return sheet
        return workbook.create_sheet(sheet_ref.value)

    def _initialise_sheet(self, sheet, header, schedule_title, version_tag):
        sheet.append([" ", version_tag])
        sheet.append([" ", schedule_title])
        sheet.append(header)

    def _get_header(self, header_elements):
        header = []
        for column in header_elements:
            column_heading = column['description']
            if column.get('unit'):
                column_heading += f' ({column['unit']})'
            header.append(column_heading)
        return header

    def _get_existing_file_name(self, filename):
        if not os.path.isfile(filename):
            wb = openpyxl.Workbook()
            wb.save(filename)
        return filename

    def _write_component_schedule(self, sheet, cell, components, header_elements):
        start_row = re.findall(r"\d+", cell)[0]
        max_col = max([len(item) for item in components])
        columns = list(self._column_generator(max_col + 1))
        item_no = 1
        row = int(start_row)
        for component in components:
            component['number'] = item_no
            for i, attributes in enumerate(header_elements):
                cell = self._cell_from_row_column(row, columns[i])
                self._write_cell(sheet, cell, component.get(attributes['hook'], ''), attributes.get('precision'), attributes.get('conversion'))
            row += 1
            item_no += 1

    def _column_generator(self, stop, start=0, step=1):
        stop = min(stop, 702)
        for alpha in range(start, stop, step):
            leading = alphabet[(alpha // 26) - 1] if (alpha // 26) > 0 else ""
            yield f"{leading}{alphabet[alpha % 26]}"

    def _cell_from_row_column(self, row, column):
        return f"{column.upper()}{row}"

    def _write_cell(self, sheet, cell, value, precision=None, conversion=None):
        sheet[cell].value = value * conversion if conversion else value
        sheet[cell].number_format = numbers.BUILTIN_FORMATS[0]
        if precision:
            sheet[cell].number_format = '#,##0.' + precision * '0'

    def _format_schedule_report(self, sheet):
        self._apply_color_scheme(sheet)
        self._apply_text_alignment(sheet)
        self._add_image(sheet)

    def _apply_color_scheme(self, sheet):
        self._format_header(sheet)
        self._format_body(sheet)
        self._format_index_bar(sheet)

    def _format_header(self, sheet):
        for row_number in range(1, 4):
            for cell in sheet[row_number]:
                cell.fill = BLUE_FILL if row_number < 3 else YELLOW_FILL
                cell.font = WHITE_FONT_LARGE if row_number == 2 else GREY_FONT_SMALL if row_number == 1 else BLUE_FONT
                if row_number == 1:
                    cell.alignment = RIGHT_BOTTOM_ALIGNMENT
                if row_number == 3:
                    cell.border = BLACK_BORDER

    def _format_body(self, sheet):
        for row in sheet.iter_rows(min_row=4, max_row=sheet.max_row, min_col=2, max_col=sheet.max_column):
            for cell in row:
                cell.font = STANDARD_FONT_SIZE
                cell.fill = GREY_FILL
                cell.border = WHITE_BORDER

    def _format_index_bar(self, sheet):
        target_column = 1
        for row_number in range(1, sheet.max_row + 1):
            sheet.cell(row=row_number, column=target_column).fill = BLUE_FILL
            sheet.cell(row=row_number, column=target_column).font = WHITE_FONT
            if row_number > 3:
                sheet.cell(row=row_number, column=target_column).border = WHITE_BORDER

    def _apply_text_alignment(self, sheet):
        alignment = Alignment(horizontal='center', vertical='center')
        for row in sheet.iter_rows(min_row=3, max_row=sheet.max_row, min_col=1, max_col=sheet.max_column):
            for cell in row:
                cell.alignment = alignment

        for column in sheet.columns:
            max_length = max(len(str(cell.value)) if cell.value is not None else 0 for cell in column)
            adjusted_width = max_length + 8
            sheet.column_dimensions[column[0].column_letter].width = adjusted_width

        sheet.column_dimensions['B'].width = SCHEDULE_COLUMN_WIDTH
        sheet.row_dimensions[1].height = SCHEDULE_HEADER_HEIGHT
        sheet.row_dimensions[3].height = SCHEDULE_HEADER_HEIGHT
        sheet.freeze_panes = 'A4'

    def _add_image(self, sheet):
        brand_image = openpyxl.drawing.image.Image(AUTOPV_LOGO_PATH)
        brand_image.height = 68.16
        brand_image.width = 140
        sheet.add_image(brand_image, 'B1')
