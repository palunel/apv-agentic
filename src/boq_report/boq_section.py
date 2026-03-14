from src.utils.model_validation import get_module_types
from src.boq_report.boq_line_factory import BoqLineBuilderFactory
from src.constants import MODULE, TRACKER


class BoqSection:
    def __init__(self, section_template, facility, blocks, build_catalogue):
        self._section_template = section_template
        self._facility = facility
        self._blocks = blocks
        self._build_catalogue = build_catalogue

        self._heading = section_template["section"]["heading"]
        self._sections = []
        self._lines = []
        self.index = ""

        self._build_section()

    def _build_section(self):
        if "sections" in self._section_template["section"]:
            for subsection_template in self._section_template["section"]["sections"]:
                self._sections.append(
                    BoqSection(subsection_template, self._facility, self._blocks, self._build_catalogue))
        if "lines" in self._section_template["section"]:
            for line_template in self._section_template["section"]["lines"]:
                if line_template["line"].get("hook") == MODULE:
                    self._create_module_section(line_template)
                elif line_template["line"].get("hook") == TRACKER:
                    self._create_tracker_section(line_template)
                else:
                    factory = BoqLineBuilderFactory().make(line_template["line"])
                    line = factory.make(line_template["line"], self._facility, self._blocks, self._build_catalogue)
                    self._lines.append(line)

    def _create_module_section(self, line_template):
        trackers = dict(sorted(self._build_catalogue.get("trackers").items()))
        modules = get_module_types(trackers)
        self._create_pv_array_section_lines(line_template, modules.values(), lambda module: module['model'])

    def _create_tracker_section(self, line_template):
        trackers = dict(sorted(self._build_catalogue.get("trackers").items()))
        self._create_pv_array_section_lines(line_template, trackers.items(), lambda tracker_mode: tracker_mode[0],
                                            lambda tracker_definition: tracker_definition[1])

    def _create_pv_array_section_lines(self, line_template, items, hook_fn, item_fn=None):
        for item_type, item in enumerate(items):
            component = item_fn(item) if item_fn else item
            item_line_template = line_template["line"].copy()
            item_line_template["description"] = self._build_pv_array_line_type(line_template, item_type)
            item_line_template['hook'] = hook_fn(item)
            factory = BoqLineBuilderFactory().make(item_line_template)
            line = factory.make(item_line_template, self._facility, self._blocks, self._build_catalogue, component)
            self._lines.append(line)

    def _build_pv_array_line_type(self, line_template, pv_array_type):
        return f"{line_template["line"]["description"]} Type {pv_array_type + 1}"

    def index_section(self):
        i = 1
        index = self.index + "."
        for line in self._lines:
            line.index = index + str(i)
            i += 1
        for section in self._sections:
            section.index = index + str(i)
            i += 1
            section.index_section()

    def to_dict(self):
        section = {"section": {
            "index": self.index,
            "heading": self._heading
        }}
        if self._sections:
            section["section"]["sections"] = [subsection.to_dict() for subsection in self._sections]
        if self._lines:
            section["section"]["lines"] = [line.to_dict() for line in self._lines]
        return section
