import json
from typing import NoReturn

import sentry_sdk
from autopv_logger.logger.loggable import get_verbose_information
from fastapi import HTTPException

from src.config import USER_ERROR_REF

with open(USER_ERROR_REF, encoding="utf-8") as error_mapping:
    ERROR_REF = json.load(error_mapping)


def handle_exception(code, message, run_id, status) -> NoReturn:
    stack_trace, local_variables = get_verbose_information()
    error_entry = next(filter(lambda entry: entry['Error code'] == code, ERROR_REF), {})

    log_error = {
        "exception_message": message,
        "error_code": error_entry.get("Error code", ""),
        "user_message": error_entry.get("User message", ""),
        "run_id": run_id,
        "local_variables": local_variables
    }

    print(json.dumps(log_error, indent=2))
    sentry_sdk.capture_exception()
    raise HTTPException(status, message)
