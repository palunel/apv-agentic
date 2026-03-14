import json
from typing import Dict, Any

import requests
from autopv_auth.authorisation import INVALID_ID
from autopv_logger.errors.errors import AutopvError
from autopv_projects.models import ProjectInformationResponse
from fastapi import Request, Depends
from starlette import status

from src.config import get_settings
from src.error_handler import handle_exception

settings = get_settings()
PROJECTS_HOST = settings.projects_host
PROJECTS_PORT = settings.projects_port


async def get_user_token(request: Request):
    return request.headers.get('authorization', INVALID_ID)


async def get_company_id_from_project_id(project_id, user_token=Depends(get_user_token)):
    try:
        project = get_project(project_id, user_token)
        return project.company_id
    except Exception as e:
        return INVALID_ID


def get_run_definition(run_id, project_id, user_token) -> Dict[str, Any]:
    try:
        protocol = "http" if settings.use_http else "https"
        host = f"{PROJECTS_HOST}:{PROJECTS_PORT}" if settings.use_http else PROJECTS_HOST

        response = requests.get(
            f"{protocol}://{host}/projects/{project_id}/run_definitions/{run_id}",
            headers={'Authorization': user_token}
        )
        response.raise_for_status()
        run_definition = json.loads(response.text)
        return json.loads(run_definition) if isinstance(run_definition, str) else run_definition
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=run_id, status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=run_id, status=status.HTTP_400_BAD_REQUEST)


def get_project(project_id, user_token) -> ProjectInformationResponse:
    protocol = "http" if settings.use_http else "https"
    host = f"{PROJECTS_HOST}:{PROJECTS_PORT}" if settings.use_http else PROJECTS_HOST

    response = requests.get(
        f"{protocol}://{host}/projects/{project_id}",
        params={'project_id': project_id},
        headers={'Authorization': user_token})
    response.raise_for_status()
    return ProjectInformationResponse.model_validate(response.json())
