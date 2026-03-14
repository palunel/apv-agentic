import tempfile
from datetime import datetime

from autopv_logger.logger.loggable import logger
from autopv_projects import ProjectInformationResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, Spacer, SimpleDocTemplate, PageBreak

from src import report_utils
from src.constants import styles, multi_column, architecture_sections, pv_array_sections
from src.report_models import PageNumCanvas
from src.report_utils import chunks
from src.utils.pdf_decoration import compute_width_fit_draw_height, MarkNextPageAsBackPage, Styles, cover_decorator


@logger
class DesignSummaryDownload:
    def __init__(self, build_config: dict, design_model, iteration_tag,
                 project_information: ProjectInformationResponse):
        self._design_model = design_model
        self._version_tag = design_model.get('version_tag')
        self._architecture = build_config.get("site", {}).get("architecture")
        self._client_name = build_config.get('project_details').get('client')
        self._site_name = project_information.project_name
        self._iteration_tag = iteration_tag
        self._location = project_information.location
        self._area = report_utils.format_round(float(build_config.get('kml_record').get('area')) / 10e3)

    def make(self):
        sections = architecture_sections[self._architecture]
        buffer = tempfile.NamedTemporaryFile()

        site_parameters = self._design_model["site_parameters"]
        site_parameters_units = report_utils.add_units_to_parameters(site_parameters)
        site_parameter_data = report_utils.prepare_design_summary_parameters_for_table(site_parameters_units)

        equipment_details = self._design_model["equipment_details"]
        equipment_details_units = report_utils.add_units_to_parameters(equipment_details)
        equipment_detail_data = report_utils.prepare_design_summary_parameters_for_table(equipment_details_units)

        system_details = self._design_model["system_details"]
        system_details_units = report_utils.add_units_to_parameters(system_details)
        system_detail_data = report_utils.prepare_design_summary_parameters_for_table(system_details_units)

        site_config = self._design_model["site_config"]
        site_config_units = report_utils.add_units_to_parameters(site_config)
        site_config_data = report_utils.prepare_design_summary_parameters_for_table(site_config_units)

        table_config = self._design_model["table_config"]
        table_config_units = report_utils.add_units_to_parameters(table_config)
        table_config_data = report_utils.prepare_design_summary_parameters_for_table(table_config_units)

        routing_config = self._design_model["routing_config"]
        routing_config_units = report_utils.add_units_to_parameters(routing_config)
        routing_config_data = report_utils.prepare_design_summary_parameters_for_table(routing_config_units)

        sorting_config = self._design_model["sorting_config"]
        sorting_config_units = report_utils.add_units_to_parameters(sorting_config)
        sorting_config_data = report_utils.prepare_design_summary_parameters_for_table(sorting_config_units)

        with open(buffer.name, "w"):
            doc = SimpleDocTemplate(
                buffer,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72,
                pagesize=A4
            )

            page_width, page_height = A4
            cover_drawn_height = compute_width_fit_draw_height(cover_decorator.cover_image, page_width)
            gap_below_image = 6 * mm

            frame_top_y = page_height - doc.topMargin
            image_bottom_y = page_height - cover_drawn_height
            spacer_height = (frame_top_y - image_bottom_y) + gap_below_image

            if spacer_height < gap_below_image:
                spacer_height = gap_below_image

            elements = [
                Spacer(1, spacer_height),

                Paragraph("DESIGN SUMMARY REPORT", style=Styles().report_title()),
                Spacer(1, 8 * mm),

                Paragraph(f"Project Name: {self._site_name}", style=Styles().report_sub_title()),
                Spacer(1, 6 * mm),
                Paragraph(f"Iteration: {self._iteration_tag}", style=Styles().report_sub_title()),
                Spacer(1, 6 * mm),

                Paragraph(f"For: {self._client_name}", style=Styles().report_sub_title()),
                Spacer(1, 6 * mm),

                Paragraph(f"Date: {datetime.today().strftime('%Y-%m-%d')}", style=Styles().report_sub_title()),
                Spacer(1, 12 * mm),

                Paragraph("""
                    Disclaimer: This report is provided by 7SecondSolar (Pty) Ltd for informational purposes only, based on calculations
                    conducted by us. While we strive for accuracy, we do not guarantee or warrant the correctness,
                    completeness, or applicability of any information presented herein. Neither 7SecondSolar (Pty) Ltd, nor
                    any of its affiliates, shall be liable for any consequences arising from the use of, or reliance on,
                    this report. All users of this report do so at their own risk and are advised to use the information
                    contained herein with discretion.
                """, style=Styles().report_disclaimer()),
                PageBreak(),

                Paragraph("1. Plant summary", styles['h1']),
                Paragraph("1.1 Site Information", styles['h2']),
                Paragraph(f"""
                    The {self._site_name} plant is located in {self._location} with a development area size of approximately 
                    {self._area} Ha. This report provides the details of the solar PV plant generated by AUTOPV™.
                    """, styles['Normal']),
                Paragraph("The table below indicates the key site parameters for the plant.", styles['Normal']),
                Paragraph("Site parameters", styles['h3']),
                report_utils.generate_pdf_table(site_parameter_data, multi_column),

                # System details
                Paragraph("System details", styles['h3']),
                report_utils.generate_pdf_table(system_detail_data, multi_column),
                Spacer(width=1, height=5 * mm),

                # Key Equipment details
                Paragraph("1.2 Plant Details", styles['h2']),
                Paragraph("The following tables provide a summary of the key PV plant details.", styles['Normal']),
                Paragraph("Key equipment details", styles['h3']),
            ]

            pv_array_values = self._design_model["pv_array_details"]
            for key, label in pv_array_sections.items():
                data = pv_array_values[key]
                equipment_detail_data.append([Paragraph(f"<i><b>{label}</b></i>")] + [Paragraph("")])
                for x in data:
                    x["parameter"] = f"{x['parameter']} [{x['unit']}]" if x["unit"] else f"{x['parameter']}"
                    equipment_detail_data.append([Paragraph(str(x["parameter"]))] + [Paragraph(str(x["value"]))])

            elements.extend([
                report_utils.generate_pdf_table(equipment_detail_data, multi_column),
                Spacer(width=1, height=5 * mm)
            ])

            # Electrical details
            headings = ["parameter", "value"]
            electrical_values = self._design_model["electrical_details"]
            electric_detail_data = [[Paragraph(heading, styles["tableHeading"]) for heading in headings]]
            for key, label in sections.items():
                data = electrical_values[key]
                electric_detail_data.append([Paragraph(f"<i><b>{label}</b></i>")] + [Paragraph("")])
                for x in data:
                    x["parameter"] = f"{x['parameter']} [{x['unit']}]" if x["unit"] else f"{x['parameter']}"
                    electric_detail_data.append([Paragraph(str(x["parameter"]))] + [Paragraph(str(x["value"]))])

            elements.extend([
                Paragraph("Electrical details", styles['h3']),
                report_utils.generate_pdf_table(electric_detail_data, multi_column),
                Paragraph("*Calculated at the PCU/PTS. Losses between PCU/PTS and POC not included", styles['Normal']),
                Spacer(width=1, height=5 * mm)
            ])

            elements.extend([
                Paragraph("2. PV Block details", styles['h1']),
                Paragraph("The details of each PV block are provided in the following table(s).", styles['Normal']),
            ])

            block_row_labels = [Paragraph("Parameter", styles["tableHeading"])]

            for key, label in sections.items():
                subheading = Paragraph(f"<i><b>{label}</b></i>")
                block_row_labels.append(subheading)
                fields = self._design_model["block_tags"][key]

                for field in fields:
                    block_row_labels.append(
                        f"{field['parameter']} [{field['unit']}]" if field["unit"] else f"{field['parameter']}"
                    )

            block_values = self._design_model["block_values"]
            for partition in chunks(block_values):
                start = list(partition)[0]
                end = list(partition)[-1]

                prepared_table = report_utils.prepare_block_partition_for_table(
                    partition, block_row_labels, self._architecture
                )
                block_title = (
                    f"PV Block Details: Blocks {start} - {end}"
                    if start != end
                    else f"PV Block Details: Blocks {start}"
                )
                elements.append(Paragraph(block_title, styles['h3']))
                elements.append(
                    report_utils.generate_pdf_table(
                        prepared_table,
                        style=multi_column,
                        column_widths=[72 * mm] + [17 * mm] * (len(prepared_table[0]) - 1)
                    )
                )
                elements.append(Spacer(width=1, height=5 * mm))

            elements.extend([
                # Site
                Paragraph("3 AUTOPV™ configuration settings", styles['h1']),
                Paragraph("3.1 Site", styles['h3']),
                report_utils.generate_pdf_table(site_config_data, multi_column),
                Spacer(width=1, height=5 * mm),

                # Table
                Paragraph("3.2 Table", styles['h3']),
                report_utils.generate_pdf_table(table_config_data, multi_column, column_widths=[77.5 * mm, 77.5 * mm]),
                Spacer(width=1, height=5 * mm),

                # Routing
                Paragraph("3.3 Routing", styles['h3']),
                report_utils.generate_pdf_table(routing_config_data, multi_column),
                Spacer(width=1, height=5 * mm),

                # Sorting
                Paragraph("3.4 Sorting", styles['h3']),
                report_utils.generate_pdf_table(sorting_config_data, multi_column),

                MarkNextPageAsBackPage(),
                PageBreak(),
                Spacer(1, 1)
            ])

            doc.build(
                elements,
                onFirstPage=cover_decorator,
                onLaterPages=cover_decorator,
                canvasmaker=lambda *args, **kwargs: PageNumCanvas(*args, version_tag=self._version_tag, **kwargs),
            )

        return buffer
