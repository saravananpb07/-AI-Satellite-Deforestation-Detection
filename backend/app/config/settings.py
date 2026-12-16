"""Application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Application ──────────────────────────────────────────────────────────
    app_name: str = "AI Deforestation Detection System"
    app_version: str = "1.0.0"
    debug: bool = False
    demo_mode: bool = True  # Controls whether mock data is returned or strict DB logic is enforced

    # ── Server ───────────────────────────────────────────────────────────────
    host: str = "0.0.0.0"
    port: int = 8000
    satellite_data_dir: str = "data/satellite"

    # ── Database ──────────────────────────────────────────────────────────────
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/deforestation_db"
    database_pool_size: int = 10
    database_max_overflow: int = 20

    # ── Security ──────────────────────────────────────────────────────────────
    secret_key: str = "change-this-in-production-secret-key"
    aes_key: str = ""  # 32-byte hex-encoded AES-256 key
    signing_private_key_path: str = "keys/private_key.pem"
    signing_public_key_path: str = "keys/public_key.pem"

    # ── CORS ──────────────────────────────────────────────────────────────────
    frontend_url: str = "http://localhost:5173"
    allowed_origins: List[str] = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ]

    # ── AI Model ──────────────────────────────────────────────────────────────
    model_path: str = "models/trained_model.pt"
    model_name: str = "YOLOv8 Forest Segmentation + Temporal Change Detector"
    model_version: str = "v2.0"
    model_confidence_threshold: float = 0.5
    temporal_model_path: str = "models/temporal_change.pt"
    unet_model_path: str = "ai_training/unet_forest/runs/resnet34_unet_2021_spatial_v2/best.pt"
    unet_normalization_path: str = "ai_training/unet_forest/normalization.json"
    deforestation_alert_threshold: float = 5.0  # Minimum % to trigger alert

    # ── Satellite APIs ────────────────────────────────────────────────────────
    copernicus_client_id: str = ""
    copernicus_client_secret: str = ""
    copernicus_token_url: str = "https://identity.dataspace.copernicus.eu/auth/realms/CDSE/protocol/openid-connect/token"
    copernicus_catalogue_url: str = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
    copernicus_processing_url: str = "https://sh.dataspace.copernicus.eu/api/v1/process"
    satellite_api_key: str = ""
    use_mock_satellite: bool = True  # Use mock data until real API is configured

    # ── Alert Delivery ────────────────────────────────────────────────────────
    authority_email: str = "alerts@tnforest.gov.in"
    authority_name: str = "Tamil Nadu Forest Department"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    use_mock_delivery: bool = True  # Use mock delivery until real SMTP is configured

    # ── Paths ─────────────────────────────────────────────────────────────────
    data_dir: str = "data"
    satellite_data_dir: str = "data/satellite"
    processed_data_dir: str = "data/processed"
    evidence_data_dir: str = "data/evidence"
    log_dir: str = "logs"

    # ── Logging ───────────────────────────────────────────────────────────────
    log_level: str = "INFO"
    log_to_file: bool = True

    @property
    def model_path_abs(self) -> Path:
        return Path(self.model_path)

    @property
    def model_exists(self) -> bool:
        return self.model_path_abs.exists()


@lru_cache
def get_settings() -> Settings:
    return Settings()
