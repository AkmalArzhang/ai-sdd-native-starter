from typing import Literal, Self

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_ignore_empty=True, extra="ignore", hide_input_in_errors=True
    )

    app_env: Literal["development", "test", "production"] = "development"
    mongodb_uri: SecretStr = SecretStr("mongodb://127.0.0.1:27017")
    mongodb_database: str = "ai_native_starter"
    mongodb_max_pool_size: int = Field(default=20, ge=1, le=200)
    cors_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    clerk_secret_key: SecretStr | None = None
    clerk_issuer: str | None = None
    clerk_jwt_key: SecretStr | None = None
    clerk_authorized_parties: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    clerk_webhook_signing_secret: SecretStr | None = None
    ai_model: str | None = None
    openai_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    google_api_key: SecretStr | None = None
    ai_timeout_seconds: float = Field(default=25, gt=0, le=120)

    @field_validator("clerk_issuer")
    @classmethod
    def validate_issuer(cls, value: str | None) -> str | None:
        if value is not None:
            if not value.startswith("https://"):
                raise ValueError("CLERK_ISSUER must be an HTTPS origin.")
            return value.rstrip("/")
        return value

    @model_validator(mode="after")
    def validate_configuration(self) -> Self:
        if bool(self.clerk_secret_key) != bool(self.clerk_issuer):
            raise ValueError("Set both CLERK_SECRET_KEY and CLERK_ISSUER.")
        if self.clerk_secret_key and not self.clerk_authorized_parties:
            raise ValueError("Configure at least one CLERK_AUTHORIZED_PARTIES origin.")
        if self.app_env == "production":
            if "mongodb_uri" not in self.model_fields_set:
                raise ValueError("Set MONGODB_URI in production.")
            if not self.clerk_secret_key:
                raise ValueError("Configure Clerk in production.")
            domains = self.cors_origins + self.clerk_authorized_parties
            if not self.cors_origins or any(
                not origin.startswith("https://") for origin in domains
            ):
                raise ValueError("Set explicit HTTPS CORS and Clerk origins in production.")
        return self
