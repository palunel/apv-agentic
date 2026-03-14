import json
from typing import Tuple

import boto3
import botocore.exceptions
from autopv_interactive_ui import SerialisedPVArrayLayout
from autopv_logger.errors.errors import AutopvError
from starlette import status

from src.config import get_settings
from src.error_handler import handle_exception
from src.utils.model_validation import get_model_version

settings = get_settings()
REGION = settings.aws_region
STORAGE_BUCKET_NAME = settings.storage_bucket_name


def get_items_storage(component_name, run_id):
    try:
        s3_client = boto3.client('s3', region_name=REGION)
        result = s3_client.get_object(Bucket=STORAGE_BUCKET_NAME, Key=f"{run_id}/{component_name}")
        if "kml" in component_name:
            kml_file = result["Body"].read().decode("utf-8")
            return kml_file
        json_content = json.loads(result["Body"].read().decode())
        return json_content
    except botocore.exceptions.ParamValidationError as error:
        code = "ARE_ERR_003"
        message = "Parameter validation error: <botocore.exceptions.ParamValidationError>"
        handle_exception(code, message, run_id, status=status.HTTP_400_BAD_REQUEST)
    except botocore.exceptions.ValidationError as error:
        code = "ARE_ERR_004"
        message = "Parameter validation error: <botocore.exceptions.ValidationError>"
        handle_exception(code, message, run_id, status=status.HTTP_400_BAD_REQUEST)
    except botocore.exceptions.ClientError as error:
        code = "ARE_ERR_005"
        message = "Unexpected error: <botocore.exceptions.ClientError>"
        handle_exception(code, message, run_id, status=status.HTTP_400_BAD_REQUEST)
    except botocore.exceptions.ConnectionError as error:
        code = "ARE_ERR_006"
        message = "Failed to establish a connection to S3"
        handle_exception(code, message, run_id, status=status.HTTP_400_BAD_REQUEST)
    except AutopvError as error:
        handle_exception(message=str(error), code=error.code, run_id=run_id, status=status.HTTP_400_BAD_REQUEST)
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=run_id, status=status.HTTP_400_BAD_REQUEST)


def get_facility_model(run_id, facility_model_keys):
    verified_facility_keys = verify_items(run_id, facility_model_keys)
    facility_model = {key: get_items_storage(key, run_id) for key in verified_facility_keys}
    return facility_model


def get_layout(run_id: str) -> Tuple[dict, str]:
    model_versions = {
        'v1.0.0': SerialisedPVArrayLayout
    }
    layout = get_facility_model(run_id, facility_model_keys=['auto_layout.json'])
    version_tag, model_name = get_model_version(model_versions, layout['auto_layout.json'])
    return layout['auto_layout.json'], version_tag


def get_kml(run_id):
    kml_content = get_items_storage('kml.kml', run_id)
    return kml_content


def verify_items(run_id, facility_model_keys):
    s3_client = boto3.client('s3', region_name=REGION)
    verified_facility_model_keys = []
    for item_key in facility_model_keys:
        if item_exists(run_id, item_key, s3_client):
            verified_facility_model_keys.append(item_key)
    return verified_facility_model_keys


def item_exists(run_id, item_key, s3_client) -> bool:
    try:
        s3_client.head_object(Bucket=STORAGE_BUCKET_NAME, Key=f"{run_id}/{item_key}")
        return True
    except botocore.exceptions.ClientError as error:
        if error.response.get('Error', {}).get('Code') == "404":
            return False
        raise
    except Exception as error:
        handle_exception(message=str(error), code=None, run_id=run_id, status=status.HTTP_400_BAD_REQUEST)


def generate_presigned_url(run_id: str, file_name: str, expiration: int = 3600):
    try:
        s3_client = boto3.client('s3', region_name=REGION)
        object_key = f"{run_id}/{file_name}"

        if file_name.endswith('.pdf'):
            content_type = 'application/pdf'
        elif file_name.endswith('.xlsx'):
            content_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        elif file_name.endswith('.csv'):
            content_type = 'text/csv'
        elif file_name.endswith('.dxf'):
            content_type = 'application/dxf'
        elif file_name.endswith('.pvc'):
            content_type = 'model/vnd.collada+xml'
        else:
            content_type = 'application/octet-stream'

        response = s3_client.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': settings.report_bucket_name,
                'Key': object_key,
                'ResponseContentType': content_type,
                'ResponseContentDisposition': f'attachment; filename="{file_name}"'
            },
            ExpiresIn=expiration
        )
        return response
    except Exception as error:
        raise AutopvError("ARE_ERR_008", f"Failed to generate presigned URL: {str(error)}")


def upload_file_stream_to_s3(file_buffer, file_name: str, run_id: str, content_type: str = 'attachment'):
    try:
        s3_client = boto3.client('s3', region_name=REGION)
        object_key = f"{run_id}/{file_name}"

        s3_client.upload_fileobj(
            file_buffer,
            settings.report_bucket_name,
            object_key,
            ExtraArgs={
                'ContentType': content_type
            }
        )

        return True

    except Exception as error:
        raise AutopvError("ARE_ERR_010", f"Failed to upload file to S3: {str(error)}")


def upload_file_to_s3(file, file_name: str, run_id: str, content_type: str = 'attachment'):
    try:
        s3_client = boto3.client('s3', region_name=REGION)
        object_key = f"{run_id}/{file_name}"

        s3_client.upload_file(
            file,
            settings.report_bucket_name,
            object_key,
            ExtraArgs={
                'ContentType': content_type
            }
        )

        return True

    except Exception as error:
        raise AutopvError("ARE_ERR_011", f"Failed to upload file to S3: {str(error)}")
