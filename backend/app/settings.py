from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    app_cors_origins: str = "http://localhost:5173"
    video_provider: str = "disabled"
    agnes_api_key: str = ""
    agnes_free_access_confirmed: bool = False
    agnes_video_model: str = "agnes-video-2.5-flash"
    agnes_base_url: str = "https://apihub.agnes-ai.com"
    agnes_request_timeout_seconds: int = 180

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [item.strip() for item in self.app_cors_origins.split(",") if item.strip()]


settings = Settings()
