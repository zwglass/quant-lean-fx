def file_lines():
    # config/settings.py - 配置文件
    lines = """from pydantic_settings import BaseSettings
from typing import List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "MT5量化交易平台"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 4
    
    # 数据库配置
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/sqlite/quant.db"
    
    # MT5配置
    MT5_PATH: str = "C:/Program Files/MetaTrader 5/terminal64.exe"
    MT5_LOGIN: int = 123456
    MT5_PASSWORD: str = "your_password"
    MT5_SERVER: str = "MetaQuotes-Demo"
    
    # WebSocket配置
    WS_MAX_CONNECTIONS: int = 100
    WS_HEARTBEAT_TIMEOUT: int = 60
    WS_PING_INTERVAL: int = 25
    
    # 安全配置
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS配置
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # 交易配置
    MAX_POSITIONS_PER_ACCOUNT: int = 10
    MAX_RISK_PER_TRADE: float = 0.02
    MIN_ACCOUNT_BALANCE: float = 100
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./data/logs/app.log"
    
    class Config:
        env_file = ".env"

settings = Settings()
"""
    return lines, 'config/settings.py'
