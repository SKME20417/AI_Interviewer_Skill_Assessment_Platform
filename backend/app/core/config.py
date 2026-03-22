from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── App ──────────────────────────────────────────────────
    environment: str = "development"
    debug: bool = False
    secret_key: str
    encryption_key: str = ""
    allowed_origins: str = "http://localhost:3000"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # ── Database ─────────────────────────────────────────────
    database_url: str
    database_pool_size: int = 20
    database_max_overflow: int = 10

    # ── Redis ────────────────────────────────────────────────
    redis_url: str
    redis_session_ttl: int = 7200  # 2 hours in seconds

    # ── Kafka ────────────────────────────────────────────────
    kafka_bootstrap_servers: str = "localhost:9092"
    kafka_consumer_group_id: str = "ai-interviewer-group"

    # ── Celery ───────────────────────────────────────────────
    celery_broker_url: str
    celery_result_backend: str

    # ── Anthropic ────────────────────────────────────────────
    anthropic_api_key: str
    anthropic_model: str = "claude-sonnet-4-6"
    anthropic_max_tokens: int = 4096

    # ── Video Provider (Daily.co) ────────────────────────────
    daily_api_key: str = ""
    daily_domain: str = ""

    # ── Azure Speech ─────────────────────────────────────────
    azure_speech_key: str = ""
    azure_speech_region: str = "eastus"
    azure_tts_voice: str = "en-US-JennyNeural"

    # ── AWS ──────────────────────────────────────────────────
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = "us-east-1"
    aws_s3_recordings_bucket: str = ""
    aws_s3_delta_lake_bucket: str = ""
    aws_cloudfront_domain: str = ""

    # ── Google Cloud ─────────────────────────────────────────
    gcp_project_id: str = ""
    bigquery_dataset_id: str = "ai_interviewer_analytics"
    google_application_credentials: str = ""

    # ── Email ────────────────────────────────────────────────
    sendgrid_api_key: str = ""
    sendgrid_from_email: str = "noreply@example.com"

    # ── ATS ──────────────────────────────────────────────────
    greenhouse_api_key: str = ""
    greenhouse_webhook_secret: str = ""
    lever_client_id: str = ""
    lever_client_secret: str = ""

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def parse_origins(cls, v: str) -> str:
        return v

    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",")]

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def kafka_servers_list(self) -> List[str]:
        return [s.strip() for s in self.kafka_bootstrap_servers.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
