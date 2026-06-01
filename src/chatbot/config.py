from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load environment values from the .env file
load_dotenv()

# Set default paths for logs
BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_LOG_DIR = BASE_DIR / "logs"

# Store app settings from the environment
class Settings(BaseSettings):
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "gemma4:31b-cloud"
    REQUEST_TIMEOUT: int = 120
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = str(DEFAULT_LOG_DIR / "chatbot.log")
    model_config = SettingsConfigDict(env_file=".env")

# Describe the request we send to Ollama
class OllamaRequest(BaseModel):
    model: str
    prompt: str
    stream: bool = True

# Describe the response we expect from Ollama
class OllamaResponse(BaseModel):
    model: str
    response: str
    done: bool
