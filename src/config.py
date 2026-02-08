from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    BOT_TOKEN: SecretStr | None = None
    ADMIN_CHAT_ID: SecretStr | None = None
    ADMIN_USER_ID: SecretStr | None = None
    ENCRYPTION_KEY: SecretStr | None = None
    DATABASE_URL: SecretStr | None = None


config = Settings()
