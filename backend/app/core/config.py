from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Offline Payment Simulation"
    database_url: str

    # Reads from .env at project root.
    # extra="ignore" tells Pydantic not to crash on the POSTGRES_* variables
    # that Docker Compose uses in the same .env file.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()