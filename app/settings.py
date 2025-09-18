from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseModel):
    WAZZUP_API_BASE: str = os.getenv("WAZZUP_API_BASE", "https://api.wazzup24.com/v3")
    WAZZUP_API_KEY: str = os.getenv("WAZZUP_API_KEY", "")
    WAZZUP_CHANNEL_ID: str = os.getenv("WAZZUP_CHANNEL_ID", "")
    WAZZUP_WEBHOOK_TOKEN: str = os.getenv("WAZZUP_WEBHOOK_TOKEN", "supersecret")
    PUBLIC_BASE_URL: str = os.getenv("PUBLIC_BASE_URL", "")

settings = Settings()
