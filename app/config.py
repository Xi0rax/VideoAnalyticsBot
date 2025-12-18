from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    bot_token: str = "<BOT_TOKEN>"
    database_url: str = "<DATABASE_URL>"
    yandex_cloud_api_key: str = "<API_KEY>"
    yandex_cloud_folder: str = "<YANDEX_CLOUD_FOLDER>"
    yandex_cloud_model: str = "yandexgpt/rc"

    class Config:
        env_file = ".env"


settings = Settings()
