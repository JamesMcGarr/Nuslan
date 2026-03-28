from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # App
    app_name: str = "Nuslan API"
    app_version: str = "0.1.0"
    debug: bool = False
    environment: str = "development"

    # Firebase
    gcp_project_id: str = ""
    firebase_credentials_path: str = ""

    # OAuth provider credentials (server-side)
    google_client_id: str = ""
    google_client_secret: str = ""
    apple_client_id: str = ""
    apple_client_secret: str = ""
    facebook_client_id: str = ""
    facebook_client_secret: str = ""
    twitter_client_id: str = ""
    twitter_client_secret: str = ""

    # AI
    ai_provider: str = "gemini"
    gemini_api_key: str = ""

    # Region
    default_region: str = "eu-west-1"

    # Rate limiting
    max_chat_messages_per_hour: int = 60

    model_config = {"env_prefix": "NUSLAN_", "env_file": ".env"}


settings = Settings()
