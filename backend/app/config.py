from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "AI Cycling Coach"
    debug: bool = True

    database_url: str = "sqlite:///./data/ai_coach.db"

    openai_api_key: str = ""
    intervals_api_key: str = ""

    nextauth_secret: str = ""
    api_token: str = "dev-token-123"
    google_client_id: str = ""

    cors_origins: list[str] = ["http://localhost:3000"]

    class Config:
        env_file = ".env"


settings = Settings()
