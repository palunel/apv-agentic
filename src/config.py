import os
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = os.path.join(BASE_DIR, '.env')
USER_ERROR_REF = os.path.join(BASE_DIR, "user_error_ref.json")


@lru_cache
def get_settings():
    return Settings()


class Settings(BaseSettings):
    stage: str = 'prod'
    use_http: bool = False

    reports_host: Optional[str] = None
    reports_port: Optional[str] = None

    projects_host: Optional[str] = None
    projects_port: Optional[str] = None

    storage_bucket_name: Optional[str] = None
    report_bucket_name: Optional[str] = None

    cognito_user_pool_id: Optional[str] = None
    aws_region: Optional[str] = None
    cognito_client_id: Optional[str] = None

    run_definitions_table: Optional[str] = None
    projects_table: Optional[str] = None

    sentry_dsn: Optional[str] = None
    environment: Optional[str] = None
    release_version: Optional[str] = None

    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding='utf-8')
