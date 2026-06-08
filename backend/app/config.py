from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "AI Cycling Coach"
    debug: bool = True

    database_url: str = "sqlite:///./data/ai_coach.db"

    openai_api_key: str = ""
    intervals_icu_api_key: str = ""

    api_token: str = "dev-token-123"

    cors_origins: list[str] = ["http://localhost:3000"]

    model_config = {"env_file": ".env"}


settings = Settings()
