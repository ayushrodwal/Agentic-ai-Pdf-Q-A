import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configuration settings for the PDF Data Extractor."""
    
    # Azure OpenAI Configuration
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_API_KEY: str = ""
    AZURE_OPENAI_API_VERSION: str = ""
    AZURE_OPENAI_DEPLOYMENT_NAME: str = ""
    AZURE_OPENAI_TEMPERATURE: float = 0.0
    
    # Application Settings
    MAX_FILE_SIZE_MB: int = 50
    SUPPORTED_FILE_TYPES: list = [".pdf"]
    UPLOAD_FOLDER: str = "uploads"
    TEMP_FOLDER: str = "temp"
    
    # LangGraph Settings
    MAX_ITERATIONS: int = 10
    MEMORY_K: int = 5
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
settings = Settings()

# Ensure directories exist
os.makedirs(settings.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(settings.TEMP_FOLDER, exist_ok=True) 