import os
import shutil
import uuid

from autopv_logger.errors.errors import AutopvError
from autopv_projects.models import ProjectInformationResponse
from starlette import status

from src.constants import ReportNames
from src.error_handler import handle_exception
from src.storage import upload_file_to_s3, upload_file_stream_to_s3, generate_presigned_url

report_names = ReportNames()


def get_reports_base_folder():
    """
    Determine the appropriate base folder for reports based on the environment.
    In AWS Lambda, use /tmp/ directory. Locally, use the 'reports/' folder.
    """
    if os.environ.get('AWS_LAMBDA_FUNCTION_NAME'):
        return '/tmp/reports'
    else:
        return 'reports'


def create_reports_folder():
    try:
        reports_base_folder = get_reports_base_folder()
        if not os.path.exists(reports_base_folder):
            os.makedirs(reports_base_folder)
        project_folder = os.path.join(reports_base_folder, uuid.uuid4().hex)
        os.makedirs(project_folder)
    except Exception as e:
        raise AutopvError("ARE_ERR_002", "An error occurred while creating a project_folder") from e
    return project_folder


def delete_reports_folder(project_folder):
    if project_folder:
        try:
            shutil.rmtree(project_folder)
        except FileNotFoundError as e:
            raise AutopvError("ARE_ERR_007", f"{project_folder} does not exist.") from e


def send_report(report_builder, file_name, run_id):
    reports_folder = create_reports_folder()
    file_path = os.path.join(reports_folder, file_name)
    try:
        report_builder.make(file_path)

        def delete_file():
            delete_reports_folder(reports_folder)

        upload_file_to_s3(file_path, file_name, run_id)
        presigned_url = generate_presigned_url(run_id, file_name)
        delete_file()
        return {"download_url": presigned_url}

    except Exception as e:
        delete_reports_folder(reports_folder)
        handle_exception(message=str(e), code=None, run_id=run_id, status=status.HTTP_400_BAD_REQUEST)


def send_streaming_report(report_builder, file_name, run_id):
    buffer = report_builder.make()
    buffer.seek(0)

    upload_file_stream_to_s3(buffer, file_name, run_id)
    presigned_url = generate_presigned_url(run_id, file_name)
    return {"download_url": presigned_url}


def get_report_file_name(project_information: ProjectInformationResponse, run_definition: dict, report_name: str,
                         file_extension: str):
    project_name = project_information.project_name
    iteration_tag = run_definition.get('tag', '')
    file_name = " - ".join(part for part in [project_name, iteration_tag, report_name] if part)
    return file_name + file_extension
