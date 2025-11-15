from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    gemini_api_key: str = os.getenv("GEMINI_API_KEY")
    app_name: str = os.getenv("APP_NAME", "Character Chatbot API")
    version: str = os.getenv("VERSION", "1.0.0")
    upload_dir: str = os.getenv("UPLOAD_DIR", "./data/uploads")
    min_character_mentions: int = int(os.getenv("MIN_CHARACTER_MENTIONS", 5))
    vector_db_type: str = os.getenv("VECTOR_DB_TYPE", "faiss")

settings = Settings()