import math
from itertools import batched

import numpy as np
from autopv_logger.errors.errors import AutopvError
from reportlab.platypus import Paragraph, Table

from src.constants import styles, subheadings, architecture_sections


def chunks(data, size=5):
    return map(dict, batched(data.items(), size))


def capitalize_text(variable):
    text = str(variable).split("_")
    return " ".join([word.title() for word in text])


def prepare_design_summary_parameters_for_table(parameters) -> list:
    headings = ["parameter", "value"]
    table = [[Paragraph(heading, styles["tableHeading"]) for heading in headings]]
    for parameter in parameters:
        if parameter["parameter"] in subheadings:
            table.append([Paragraph(f"<i><b>{parameter['value']}</b></i>")] + [Paragraph("")])
        else:
            table.append([Paragraph(str(param)) for label, param in parameter.items() if label in headings])
    return table


def prepare_preconfig_parameters_for_table(parameters) -> list:
    table = [[Paragraph(heading, styles["tableHeading"]) for heading in parameters[0].keys()]]
    for parameter in parameters:
        if parameter["parameter"] in subheadings:
            table.append([Paragraph(f"<i><b>{parameter['value']}</b></i>")] + [Paragraph("")])
        else:
            table.append([Paragraph(str(param)) for param in parameter.values()])
    return table


def add_units_to_parameters(fields):
    for field in fields:
        field["parameter"] = f"{field["parameter"]} [{field["unit"]}]" if field["unit"] else f"{field["parameter"]}"
    return fields


def prepare_block_partition_for_table(partition: dict, block_row_labels: list, architecture: str) -> list:
    sections = architecture_sections[architecture]
    restructured_blocks = []
    transposed_table = []
    restructured_blocks.append(block_row_labels)

    for block_key, block_value in partition.items():
        flat_values = [Paragraph(block_key, styles["tableHeading"])]
        for section in sections:
            data = block_value[section]
            flat_values.append(Paragraph(""))
            for x in data:
                flat_values.append(x["value"])
        restructured_blocks.append(flat_values)

    test_list = np.array(restructured_blocks)
    transposed_table = np.transpose(test_list)

    return transposed_table.tolist()


def generate_pdf_table(data, style=None, column_widths=None, hAlign='LEFT', keep_with_next=False) -> Table:
    table = Table(data, colWidths=column_widths, hAlign=hAlign)
    table.setStyle(style)
    table.keepWithNext = keep_with_next
    return table


def format_round(number):
    """
    This method takes in an integer or float value, determines it size and rounds it to a specific number of decimal places accordingly.

    A number between 1 and 10 or -1 and -10 gets 3 decimal places

    A number between 10 and 100 or -10 and -100 gets 2 decimal places

    A number between 100 and 1000 or -100 and -1000 gets 1 decimal places

    A number greater than 1000 or less than -1000 gets no decimal places

    A number that contains 4 or more leading zeros in their decimal places gets converted to 'e' notation.
    [i.e. 0.00000567 = 5.67e-06]

    :param number: integer/float
    :return: integer/float
    """

    if number is not None:

        if isinstance(number, str):
            if number.strip() == '':
                return ''
            else:
                number = float(number)
                if number % 1 == 0:
                    number = int(number)
                    return number

        if number >= 1000 or number <= -1000 or number == 0:
            return round(number)

        if 100 <= abs(number) < 1000:
            return round(number, 1)

        if 10 <= abs(number) < 100:
            return round(number, 2)

        if 0.01 <= abs(number) < 10:
            return round(number, 3)

        if abs(number) < 0.01:
            exponent = int(math.floor(math.log10(abs(number))))
            significand = round(number / (10 ** exponent), 3)
            return f"{significand}e{exponent}"

    return None


def comma_format(number):
    return f'{number:,}'


def text_to_values(text: str):
    values = text.replace(',', '').split(' ')
    available_coordinates = len(values)
    try:
        x = float(values[0])
        y = float(values[1]) if available_coordinates > 1 else 0
        z = float(values[2]) if available_coordinates > 2 else 0
    except ValueError:
        message = f'Invalid value for text parameter ({text}) while initialising Point object.'
        print(message)
        raise AutopvError("ACR_ERR_006", message)
    return {'x': x, 'y': y, 'z': z}


def string_to_float(text: str) -> tuple[float, float, float]:
    values = text.replace(',', '').split(' ')
    available_coordinates = len(values)
    try:
        x = float(values[0])
        y = float(values[1]) if available_coordinates > 1 else 0
        z = float(values[2]) if available_coordinates > 2 else 0
    except ValueError:
        message = f'Invalid value for text parameter ({text}) while initialising Point object.'
        print(message)
        raise AutopvError("ACR_ERR_006", message)
    return x, y, z


def parse_tracker_name(tracker_name):
    return tracker_name.replace('_', ' ').title()
