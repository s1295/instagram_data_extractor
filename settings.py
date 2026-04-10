from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    cookies_file: str = "cookies/instagram_cookies.json"
    scrape_timeout_seconds: int = 150
    playwright_channel: str = "chrome"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()

