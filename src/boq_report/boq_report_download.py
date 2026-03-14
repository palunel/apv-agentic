from abc import ABC, abstractmethod

from src.boq_report.boq_report import BoqReport


class BoqReportDownload(ABC):
    def __init__(self, build_config: dict, boq_model: BoqReport, version_tag: str):
        self._build_config = build_config
        self._boq_model = boq_model.to_dict()
        self._version_tag = version_tag
        self._ac_power_actual = build_config.get('sizing', {}).get('ac_power_actual')
        self._dc_power_actual = build_config.get('sizing', {}).get('dc_power_actual')

    @staticmethod
    @abstractmethod
    def _prepare(model):
        """
        Abstract static method for preparing lines from a model.
        Must be implemented by subclasses.
        """
        pass

    @staticmethod
    @abstractmethod
    def make(self):
        """Abstract static method for creating an Excel report document
            and initiating download processes"""
        pass

    @staticmethod
    @abstractmethod
    def _create_header_section(self, sheet):
        """Abstract static method for creating the header section"""
        pass

    @staticmethod
    @abstractmethod
    def _populate_header_section(self, sheet):
        """Abstract static method for populating the header section"""
        pass

    @staticmethod
    @abstractmethod
    def _format_header_section(self, sheet):
        """Abstract static method for formatting the header section"""
        pass


    @staticmethod
    @abstractmethod
    def _populate_boq_sections(self, prepared_lines, sheet):
        """Abstract static method for populating boq report sections"""
        pass

    @staticmethod
    @abstractmethod
    def _format_boq_sections(self, sheet):
        """Abstract static method for formatting boq report sections"""
        pass

    @staticmethod
    @abstractmethod
    def _format_indexing(self, sheet):
        """Abstract static method for formatting the indexing sections"""
        pass

    @staticmethod
    @abstractmethod
    def _format_standard_rows(self, index, number, sheet, line):
        """Abstract static method for formatting standard rows"""
        pass

    @staticmethod
    def _format_special_numbers(self, sheet):
        """Abstract static method for cleaning cell values and subsequently calling the thousand comma separator
         and scientific notation formatting methods"""
        for row in sheet.iter_rows(min_row=7):
            for cell in row:
                value = cell.value
                if not isinstance(value, (int, float)):
                    continue
                if isinstance(value, float) and value.is_integer():
                    value = int(value)
                cell.value = value

                self._format_thousand_comma_separator(cell)
                self._format_scientific_notation(cell)

    @staticmethod
    def _format_thousand_comma_separator(cell):
        """Abstract static method for formatting numbers above 1000 with the thousand comma separator"""
        value = cell.value
        cell.number_format = '#,##0' if isinstance(value, int) else '#,##0.###'

    @staticmethod
    def _format_scientific_notation(cell):
        """Abstract static method for formatting numbers between 0 and 0.01 with scientific notation"""
        value = cell.value
        if value < 0.01 and value != 0:
            cell.number_format = "0.0000E+00"

    @staticmethod
    @abstractmethod
    def _place_logo(self, block_ids, sheet):
        """Abstract static method for placing the logo on the sheet"""
        pass
