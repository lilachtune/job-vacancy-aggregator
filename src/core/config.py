from pydantic import BaseModel, Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseModel):
    host: str | None = None
    port: int | None = None
    user: str | None = None
    password: str | None = None
    name: str | None = None

    sqlite_path: str = "./parser_lab.sqlite"

    @computed_field
    def database_url(self) -> str:
        """
        Автоматический выбор базы данных:
        - Если есть настройки PostgreSQL - используем их
        - Если нет - используем SQLite
        """
        if self._has_postgres_config():
            return (
                f"postgresql://{self.user}:{self.password}"
                f"@{self.host}:{self.port}/{self.name}"
            )
        else:
            return f"sqlite:///{self.sqlite_path}"

    def _has_postgres_config(self) -> bool:
        """Проверяем, есть ли полные настройки для PostgreSQL"""
        return all([self.host, self.user, self.password, self.name])

    @computed_field
    def db_type(self) -> str:
        """Определяем тип базы данных"""
        return "postgresql" if self._has_postgres_config() else "sqlite"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
    )

    debug: bool = False
    app_version: str = "0.1.0"
    environment: str = "dev"
    enable_front_routers: bool = True
    cache_ttl_days: int = 30

    target_items_count: int = 1000

    database: DatabaseSettings = Field(default_factory=DatabaseSettings)


settings = Settings()
