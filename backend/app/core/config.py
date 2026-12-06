"""Application configuration module using Pydantic Settings."""

import json
from typing import List, Optional, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application runtime and security settings."""

    # Project Metadata
    PROJECT_NAME: str = "CloudOps Sentinel"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Intelligent Cloud Monitoring and Auto-Remediation Platform"
    API_V1_PREFIX: str = "/api/v1"

    # Runtime Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS Settings
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    CORS_ORIGIN_REGEX: Optional[str] = None

    # Deployment Metadata Overrides (optional; defaults preserved for local/tests)
    RELEASE_TAG: Optional[str] = None
    COMMIT_SHA: Optional[str] = None
    GIT_BRANCH: Optional[str] = None
    RENDER_GIT_COMMIT: Optional[str] = None
    RENDER_GIT_BRANCH: Optional[str] = None

    # Cloud Simulation Notice
    IS_SIMULATED: bool = True
    SIMULATION_REGION: str = "us-east-1"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        """Parse comma-separated or JSON array strings into normalized origin URLs."""
        if isinstance(v, str):
            stripped = v.strip()
            if not stripped:
                return []
            if stripped.startswith("["):
                try:
                    parsed = json.loads(stripped)
                    if isinstance(parsed, list):
                        return [
                            str(origin).strip().rstrip("/")
                            for origin in parsed
                            if str(origin).strip()
                        ]
                except json.JSONDecodeError:
                    pass
            return [
                origin.strip().rstrip("/")
                for origin in stripped.split(",")
                if origin.strip()
            ]
        if isinstance(v, list):
            return [
                str(origin).strip().rstrip("/")
                for origin in v
                if str(origin).strip()
            ]
        return []

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
