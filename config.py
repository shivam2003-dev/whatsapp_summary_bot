"""
Configuration management for the WhatsApp bot.
"""
import os
from typing import List
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Bot configuration from environment variables."""
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
    TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER')
    BOT_NAME = os.getenv('BOT_NAME', 'summarizer')
    
    # Target numbers
    TARGET_NUMBERS_RAW = os.getenv('TARGET_NUMBERS', '')
    TARGET_NUMBERS: List[str] = [
        num.strip() for num in TARGET_NUMBERS_RAW.split(',') if num.strip()
    ]
    
    # LLM Configuration
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'openai')
    
    # OpenAI
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')
    OPENAI_BASE_URL = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
    
    # Anthropic (Claude)
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
    ANTHROPIC_MODEL = os.getenv('ANTHROPIC_MODEL', 'claude-3-sonnet-20240229')
    
    # Google (Gemini)
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-pro')
    
    # Local LLM
    LOCAL_LLM_BASE_URL = os.getenv('LOCAL_LLM_BASE_URL', 'http://localhost:11434/v1')
    LOCAL_LLM_MODEL = os.getenv('LOCAL_LLM_MODEL', 'llama2')
    LOCAL_LLM_API_KEY = os.getenv('LOCAL_LLM_API_KEY', 'not-needed')
    
    # Bot Settings
    DAILY_SUMMARY_TIME = os.getenv('DAILY_SUMMARY_TIME', '23:59')
    DEFAULT_SUMMARY_HOURS = int(os.getenv('DEFAULT_SUMMARY_HOURS', '24'))
    TIMEZONE = os.getenv('TIMEZONE', 'UTC')
    
    # Database
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./whatsapp_bot.db')
    
    # Flask Server
    FLASK_PORT = int(os.getenv('FLASK_PORT', '5000'))
    FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required configuration."""
        required_fields = [
            ('TWILIO_ACCOUNT_SID', cls.TWILIO_ACCOUNT_SID),
            ('TWILIO_AUTH_TOKEN', cls.TWILIO_AUTH_TOKEN),
            ('TWILIO_WHATSAPP_NUMBER', cls.TWILIO_WHATSAPP_NUMBER),
        ]
        
        missing = [name for name, value in required_fields if not value]
        
        if missing:
            raise ValueError(f"Missing required configuration: {', '.join(missing)}")
        
        # Validate LLM configuration based on provider
        if cls.LLM_PROVIDER == 'openai' and not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required when LLM_PROVIDER is 'openai'")
        elif cls.LLM_PROVIDER == 'claude' and not cls.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is required when LLM_PROVIDER is 'claude'")
        elif cls.LLM_PROVIDER == 'gemini' and not cls.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is required when LLM_PROVIDER is 'gemini'")
        
        return True
