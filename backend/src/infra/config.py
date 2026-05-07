from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    pg_user: str = "postgres"
    pg_password: str = "postgres"
    pg_host: str = "localhost"
    pg_port: int = 5432
    pg_db: str = "mimir"
    pg_min_size = 1
    pg_max_size = 10
    pg_timeout = 30
    pg_max_inactive_connection_lifetime = 300

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")