from datetime import datetime

import numpy as np
import plotly.graph_objects as go
from autopv_logger.logger.loggable import logger
from autopv_projects import ProjectInformationResponse
from math import log10
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, Spacer, SimpleDocTemplate, PageBreak, Image, KeepTogether

from src import report_utils
from src.constants import (
    styles, multi_column_yield, open_multi_column, waterfall_layout,
    months, multi_column, COLUMN_HEADINGS, COLUMN_WIDTH, CENTRE, MULTI_COLUMN_WIDTH, ALT_COLUMN_WIDTH, CENTRAL_ARCH,
    MULTI_TRACKER_KEY
)
from src.report_models import PageNumCanvas
from src.report_utils import format_round, comma_format
from src.utils.pdf_decoration import compute_width_fit_draw_height, MarkNextPageAsBackPage, Styles, cover_decorator


@logger
class YieldReportDownload:
    def __init__(self, yield_model, run_definition, design_type, project_information: ProjectInformationResponse):
        self._yield_model = yield_model
        self._version_tag = yield_model.get('version_tag')
        self._design_type = design_type
        self._run_definition = run_definition
        self._architecture = run_definition.get('build_config', {}).get('site', {}).get('architecture')
        self._site_name = project_information.project_name
        self._client_name = run_definition.get('build_config', {}).get('project_details', {}).get('client', '')
        self._iteration_tag = run_definition.get('tag', '')

    def make(self, file_name):
        folder_path = file_name.rsplit('/', 1)[0]
        results, legend = self._get_accumulated_results()
        results_transpose = np.transpose(np.array(results)).tolist()
        production_graph = self._create_production_graph(folder_path)
        pr_graph = self._create_performance_ratio_graph(folder_path)
        losses = self._format_table_data(self._yield_model.get('losses_diagram'), separated_units=True)
        losses_transpose = list(map(list, zip(*losses)))
        waterfall_diagram = self._create_waterfall_diagram(folder_path, losses_transpose)

        elements = [
            self._get_title_page(),
            self._get_system_page(),
            self._get_pv_array_page(),
            self._get_losses_page(),
            self._get_results_page(results_transpose, legend, production_graph, pr_graph),
            self._get_waterfall_losses_page(waterfall_diagram),
            self._get_last_page()
        ]

        self._write_file(file_name, elements)

    def _get_accumulated_results(self):
        results = [[' '] + [' '] + months + ['Year']]
        legend = []
        accumulated_results = self._format_table_data(self._yield_model.get('accumulated_results'),
                                                      separated_units=True)
        for result in accumulated_results:
            results.append(
                [result[0]] + [result[1]] + [
                    comma_format(format_round(value)) if isinstance(format_round(value), int) else f'{value:,.2f}'
                    for value in result[2]
                ]
            )
            legend.append([result[0]] + [result[3]])
        for i in range(len(legend) // 2):
            legend[i] += legend[i + (len(legend) // 2 + 1)]
        return results, legend

    def _create_production_graph(self, folder_path):
        file_path = '/'.join([folder_path] + ['production_graph'])
        results = self._yield_model['accumulated_results']['lines']['energy_grid']['quantity']
        ac_losses = self._yield_model['combined_losses']['lines']['system_losses']['quantity']
        dc_losses = self._yield_model['combined_losses']['lines']['collection_losses']['quantity']

        monthly_results = results[:-1]
        fig = go.Figure(data=[go.Bar(x=months, y=monthly_results, name='Effective Output', marker_color="#FCC509")])
        fig.add_trace(go.Bar(x=months, y=ac_losses, name='System Losses', marker_color="#669E9E"))
        fig.add_trace(go.Bar(x=months, y=dc_losses, name='Collection Losses', marker_color="#336671"))
        fig.update_layout(
            xaxis_title='Month',
            yaxis_title='Energy [MWh]',
            barmode='stack',
            margin=dict(l=0, r=20, t=10, b=0, pad=0),
            legend=dict(yanchor="bottom", y=0.05, xanchor="right", x=0.97),
        )
        fig.update_yaxes(dtick=10 ** int(log10(np.mean(monthly_results))))
        fig.write_image(file=file_path, width=550, height=320, scale=2, format='png')
        return file_path

    def _create_performance_ratio_graph(self, folder_path):
        file_path = '/'.join([folder_path] + ['pr_graph'])
        monthly_performance_ratio = self._yield_model['accumulated_results']['lines']['performance_ratio']['quantity'][
            :-1]
        fig = go.Figure(data=[go.Bar(x=months, y=monthly_performance_ratio, marker_color="#336671")])
        fig.update_layout(xaxis_title='Month', yaxis_title='Performance Ratio [%]',
                          margin=dict(l=0, r=20, t=10, b=0, pad=0))
        fig.update_yaxes(range=[min(monthly_performance_ratio) - 5, max(monthly_performance_ratio) + 5])
        fig.write_image(file=file_path, width=550, height=320, scale=2, format='png')
        return file_path

    def _write_file(self, file_name, elements):
        doc = SimpleDocTemplate(
            file_name,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72,
            pagesize=A4,
        )

        doc.build(
            sum(elements, []),
            onFirstPage=cover_decorator,
            onLaterPages=cover_decorator,
            canvasmaker=lambda *args, **kwargs: PageNumCanvas(*args, version_tag=self._version_tag, **kwargs),
        )

    def _format_table_data(self, data, separated_units=False, for_table_display=False):
        formatted_data = []
        for line in data['lines'].values():
            if MULTI_TRACKER_KEY in line:
                formatted_line = [Paragraph(f"<i>{line['description']}</i>")]
                formatted_data.append(formatted_line)
                continue

            formatted_line = [line['description']]
            if line.get('unit') and separated_units:
                formatted_line.append(line['unit'])
            if line.get('unit') and not separated_units:
                formatted_line[0] += f" [{line['unit']}]"
            formatted_line.append(line['quantity'])
            if line.get('measure'):
                formatted_line.append(line['measure'])
            if for_table_display:
                formatted_line[0] = Paragraph(formatted_line[0])
            formatted_data.append(formatted_line)
        return formatted_data

    def _get_title_page(self):
        """
        Match DesignSummaryDownload:
          - cover image drawn by UnifiedCoverBackDecorator
          - spacer pushes text below the image
        """
        page_width, page_height = A4
        cover_drawn_height = compute_width_fit_draw_height(cover_decorator.cover_image, page_width)
        gap_below_image = 6 * mm

        top_margin = 72  # matches _write_file()
        frame_top_y = page_height - top_margin
        image_bottom_y = page_height - cover_drawn_height
        spacer_height = (frame_top_y - image_bottom_y) + gap_below_image
        if spacer_height < gap_below_image:
            spacer_height = gap_below_image

        return [
            Spacer(1, spacer_height),

            Paragraph(f"ENERGY YIELD REPORT - {self._design_type.upper()} DESIGN", style=Styles().report_title()),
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
        ]

    def _get_system_page(self):
        site_parameters = self._format_table_data(self._yield_model.get('site_parameters'), for_table_display=True)
        system_parameters = self._format_table_data(self._yield_model.get('system_parameters'), for_table_display=True)
        models = self._format_table_data(self._yield_model.get('models'), for_table_display=True)
        return [
            Paragraph("1.1 Project Summary", styles['h2']),
            KeepTogether([
                Paragraph(self._yield_model['site_parameters']['heading'], styles['h3']),
                report_utils.generate_pdf_table(COLUMN_HEADINGS + site_parameters, multi_column, COLUMN_WIDTH, CENTRE,
                                                keep_with_next=True)
            ]),
            KeepTogether([
                Paragraph(self._yield_model['system_parameters']['heading'], styles['h3']),
                report_utils.generate_pdf_table(COLUMN_HEADINGS + system_parameters, multi_column, COLUMN_WIDTH, CENTRE,
                                                keep_with_next=True),
            ]),
            KeepTogether([
                Paragraph(self._yield_model['models']['heading'], styles['h3']),
                report_utils.generate_pdf_table(COLUMN_HEADINGS + models, multi_column, COLUMN_WIDTH, CENTRE,
                                                keep_with_next=True),
            ]),
            PageBreak(),
        ]

    def _get_pv_array_page(self):
        module = self._format_table_data(self._yield_model.get('module'), for_table_display=True)
        if self._architecture == CENTRAL_ARCH:
            pcu = self._format_table_data(self._yield_model.get('pcu'), for_table_display=True)
            equipment = [
                KeepTogether([
                    Paragraph(self._yield_model['pcu']['heading'], styles['h3']),
                    report_utils.generate_pdf_table(COLUMN_HEADINGS + pcu, multi_column, COLUMN_WIDTH, CENTRE,
                                                    keep_with_next=True),
                ])
            ]
        else:
            string_inverter = self._format_table_data(self._yield_model.get('string_inverter'), for_table_display=True)
            pts = self._format_table_data(self._yield_model.get('pts'), for_table_display=True)
            equipment = [
                KeepTogether([
                    Paragraph(self._yield_model['string_inverter']['heading'], styles['h3']),
                    report_utils.generate_pdf_table(COLUMN_HEADINGS + string_inverter, multi_column, COLUMN_WIDTH,
                                                    CENTRE, keep_with_next=True),
                ]),
                KeepTogether([
                    Paragraph(self._yield_model['pts']['heading'], styles['h3']),
                    report_utils.generate_pdf_table(COLUMN_HEADINGS + pts, multi_column, COLUMN_WIDTH, CENTRE,
                                                    keep_with_next=True)
                ]),
            ]
        return [
            Paragraph("1.2 Equipment Details", styles['h2']),
            KeepTogether([
                Paragraph(self._yield_model['module']['heading'], styles['h3']),
                report_utils.generate_pdf_table(COLUMN_HEADINGS + module, multi_column, COLUMN_WIDTH, CENTRE,
                                                keep_with_next=True)
            ])
        ] + equipment + [PageBreak()]

    def _get_losses_page(self):
        collection_losses = self._format_table_data(self._yield_model.get('collection_losses'), for_table_display=True)
        system_losses = self._format_table_data(self._yield_model.get('system_losses'), for_table_display=True)
        return [
            Paragraph("1.3 Losses", styles['h2']),
            KeepTogether([
                Paragraph(self._yield_model['collection_losses']['heading'], styles['h3']),
                report_utils.generate_pdf_table(COLUMN_HEADINGS + collection_losses, multi_column, COLUMN_WIDTH, CENTRE,
                                                keep_with_next=True),
            ]),
            KeepTogether([
                Paragraph(self._yield_model['system_losses']['heading'], styles['h3']),
                report_utils.generate_pdf_table(COLUMN_HEADINGS + system_losses, multi_column, COLUMN_WIDTH, CENTRE,
                                                keep_with_next=True),
            ]),
            PageBreak(),
        ]

    def _get_results_page(self, results_transpose, legend, production_graph, pr_graph):
        results = self._format_table_data(self._yield_model.get('results'), for_table_display=True)
        return [
            Paragraph("1.4 Results", styles['h2']),
            KeepTogether([
                Paragraph('Results Summary', styles['h3']),
                report_utils.generate_pdf_table(COLUMN_HEADINGS + results, multi_column, COLUMN_WIDTH, CENTRE,
                                                keep_with_next=True),
            ]),
            Spacer(width=1, height=5 * mm),
            KeepTogether([
                Paragraph('Monthly Averages', styles['h3']),
                report_utils.generate_pdf_table(results_transpose, multi_column_yield, MULTI_COLUMN_WIDTH, CENTRE,
                                                keep_with_next=True),
                Spacer(width=1, height=5 * mm),
                Paragraph('Legend', styles['h4']),
                report_utils.generate_pdf_table(legend[0:5], open_multi_column, ALT_COLUMN_WIDTH, CENTRE,
                                                keep_with_next=True),
                Spacer(width=1, height=2 * mm),
                Paragraph('Note: G_POA and G_EFF values are averaged over the different tracker types.'),
            ]),
            PageBreak(),
            KeepTogether([
                Paragraph("Monthly Energy Production", styles['h3']),
                Image(production_graph, width=520, height=300),
            ]),
            KeepTogether([
                Paragraph("Performance Ratio", styles['h3']),
                Image(pr_graph, width=520, height=300),
            ]),
            PageBreak(),
        ]

    def _get_waterfall_losses_page(self, waterfall_diagram):
        return [
            Paragraph("1.5 Losses Diagram", styles['h2']),
            Image(waterfall_diagram, width=550, height=600),
            PageBreak(),
        ]

    def _get_last_page(self):
        """
        Match DesignSummaryDownload:
          - mark next page as back page
          - PageBreak
          - Spacer(1,1) to force that last page to exist
        """
        return [
            MarkNextPageAsBackPage(),
            PageBreak(),
            Spacer(1, 1),
        ]

    def _create_waterfall_diagram(self, folder_path, losses_data):
        file_path = '/'.join([folder_path] + ['waterfall_diagram'])
        y, units, x, measure = losses_data
        x_relative, units_relative, y_relative, measure_relative = x[0:], units[0:], y[0:], measure[0:]
        x_text = x[0:]

        for i in range(len(measure_relative)):
            if measure_relative[i] == 'total':
                x_relative[i] = 0

        first = x_relative[0]
        final = [first]
        for val in x_relative[1:]:
            next_value = first * (1 + val * 0.01)
            final.append(-1 * (first - next_value))
            first = next_value

        x_lower_limit = x_text[-1] - 0.1 * x_text[-1]
        x_upper_limit = x_text[0] + 0.1 * x_text[0]

        for i in range(len(measure_relative)):
            if measure_relative[i] == 'relative':
                x_text[i] = f'{x_text[i]:,.2f}{units_relative[i]}'
            if measure_relative[i] == 'total' or measure_relative[i] == 'absolute':
                x_text[i] = f'{x_text[i]:,.0f} {units_relative[i]}'

        bold_headings = ['Nominal Array Energy', 'Energy at Inverter Input', 'Energy at Inverter Output',
                         'Annual Energy Into Grid']

        waterfall_layout.update({
            'x': final,
            'y': [f'<b>{label}</b>' if label in bold_headings else label for label in y_relative],
            'measure': measure_relative,
            'text': x_text,
        })

        fig = go.Figure(data=go.Waterfall(waterfall_layout), layout={'margin': dict(l=0, r=20, t=20, b=0, pad=0)})
        fig.update_layout(yaxis_title="")
        fig.update_yaxes(autorange="reversed", tickfont={'size': 12})
        fig.update_xaxes(range=[x_lower_limit, x_upper_limit], showticklabels=False)
        fig.write_image(file=file_path, width=550, height=600, scale=2, format='png')
        return file_path
