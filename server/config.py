from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    db_url: str
    upload_dir: Path = Path("uploads")


settings = Settings()
