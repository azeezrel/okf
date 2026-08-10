import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    
    # Model settings
    DEFAULT_MODEL = os.getenv('DEFAULT_MODEL', 'local')
    LOCAL_MODEL_PATH = os.getenv('LOCAL_MODEL_PATH', 'models/tinyllama-1.1b-chat-v1.0.0_4_K_M.gguf')
    
    # API Keys
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
    
    # File paths
    NOTES_FOLDER = os.getenv('NOTES_FOLDER', 'notes')
    EXPORT_FOLDER = os.getenv('EXPORT_FOLDER', 'exports')
    
    # Server settings
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'