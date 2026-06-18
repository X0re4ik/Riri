from pydantic import BaseModel, Field
from pydantic_settings import (
    BaseSettings,
    YamlConfigSettingsSource,
    PydanticBaseSettingsSource,
)
from typing import Tuple, Type


class LLMConfig(BaseModel):
    model: str = "gemini-2.5-pro"
    google_api_key: str = ""

    @property
    def api_key(self) -> str:
        return self.google_api_key


class PostgreSQLConfig(BaseModel):
    url: str

    @property
    def psycopg_url(self) -> str:
        return self.url.replace("postgresql+asyncpg://", "postgresql://")


class ProjectConfig(BaseSettings):
    db: PostgreSQLConfig = Field(default_factory=PostgreSQLConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)

    model_config = {"yaml_file": "config.yaml"}

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: Type[BaseSettings],
        **_kwargs,
    ) -> Tuple[PydanticBaseSettingsSource, ...]:
        return (YamlConfigSettingsSource(settings_cls),)


PROJECT_CONFIG = ProjectConfig()
