import os
from dataclasses import dataclass
from pathlib import Path

@dataclass
class Settings:
    # Database
    DB_PATH: str = str(Path(__file__).parent.parent.parent / "derived_analytics.db")
    
    # Currencies
    CURRENCIES: list = None
    
    # API settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # CORS
    CORS_ORIGINS: list = None
    
    def __post_init__(self):
        if self.CURRENCIES is None:
            self.CURRENCIES = ["EUR", "GBP", "USD"]
        
        if self.CORS_ORIGINS is None:
            self.CORS_ORIGINS = ["*"]

settings = Settings()
