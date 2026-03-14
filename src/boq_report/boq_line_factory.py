from src.boq_report.boq_line_builder import ComponentLineBuilder, CalculatedLineBuilder, ActivityLineBuilder


class BoqLineBuilderFactory:
    def make(self, line_template):
        has_hook = "hook" in line_template
        has_model = "model" in line_template

        if has_hook and has_model:
            return ComponentLineBuilder(line_template["description"])
        if has_hook and not has_model:
            return CalculatedLineBuilder(line_template["description"])
        if not has_hook and not has_model:
            return ActivityLineBuilder(line_template["description"])
        return None
