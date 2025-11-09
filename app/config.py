from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    # OpenAI API Configuration
    OPENAI_API_KEY: str
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID: str
    TWILIO_AUTH_TOKEN: str
    TWILIO_PHONE_NUMBER: str
    
    # Ngrok Configuration
    NGROK_AUTH_TOKEN: str
    
    # Conversation Settings
    MAX_CONVERSATION_TURNS: int = 10
    
    # Audio Settings
    DEFAULT_SAMPLE_RATE: int = 16000
    DEFAULT_AUDIO_FORMAT: str = "wav"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

@lru_cache()
def get_settings():
    return Settings()
