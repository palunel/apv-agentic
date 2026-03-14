from src.boq_report.boq_section import BoqSection


class BoqReport:
    def __init__(self, template, facility, blocks, build_catalogue):
        self._template = template
        self._facility = facility
        self._blocks = blocks
        self._build_catalogue = build_catalogue

        self._sections = []
        for section_template in self._template:
            self._sections.append(BoqSection(section_template, facility, blocks, build_catalogue))

        self.index_report()

    def index_report(self):
        i = 1
        for section in self._sections:
            section.index = str(i)
            i += 1
            section.index_section()

    def to_dict(self):
        return [section.to_dict() for section in self._sections]
