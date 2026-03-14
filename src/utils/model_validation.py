import json
from collections import defaultdict
from typing import Dict, Any, Tuple, List

from pydantic import TypeAdapter
from pydantic import ValidationError as PydanticValidationError
from pydantic_core import ValidationError as CoreValidationError


def get_model_version(model_versions: Dict[str, Any], facility_model) -> Tuple[str, str]:
    for version_tag, model in model_versions.items():
        if matches_type(facility_model, model):
            return version_tag, model.__name__
    raise TypeError(
        f"Unsupported facility model type. Expected {[model.__name__ for model in model_versions.values()]}.")


def matches_type(data: dict, model: type) -> bool:
    try:
        TypeAdapter(model).validate_python(data)
        return True
    except (PydanticValidationError, CoreValidationError) as error:
        model_errors = count_errors(error.errors())
        print(f"Model: {model.__name__} - The following model fields are missing or have type errors:")
        print(json.dumps(model_errors, indent=2))
        return False


def get_template_version(model_name: str, template_versions: Dict[str, List[str]]) -> str:
    for template_version, model_names in template_versions.items():
        if model_name in model_names:
            return template_version
    raise TypeError(f"No template was found for the provided facility model type.")


def count_errors(errors):
    model_errors = {}
    for error in errors:
        attribute = error["loc"][-1]
        update_error_counts(attribute, error, model_errors)
    return model_errors


def update_error_counts(attribute, error, layout_errors):
    model = error["loc"][0]
    layout_errors.setdefault(model, {})
    layout_errors[model].setdefault(attribute, 0)
    layout_errors[model][attribute] += 1


def get_module_types(trackers: dict):
    module_types = defaultdict(dict)
    for tracker in trackers.values():
        if tracker['pv_module']['model'] not in module_types:
            module_types[tracker['pv_module']['model']] = tracker['pv_module']
    return module_types


def get_architecture_name(architecture_tag):
    architecture_map = (
            dict.fromkeys(['001', 'DcDc'], 'Central Inverter') |
            dict.fromkeys(['010', 'DcAc'], 'String Inverter') |
            dict.fromkeys(['100', 'DcAcAc'], 'String Inverter with Combiner Boxes')
    )

    return architecture_map.get(architecture_tag)
