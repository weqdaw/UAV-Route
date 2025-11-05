from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    """应用设置"""
    # API配置
    api_host: str = "0.0.0.0"
    api_port: int = 11451
    api_title: str = "航点优化API"
    api_version: str = "1.0.0"
    
    # CORS配置
    cors_origins: List[str] = ["*"]
    
    # 算法默认参数
    default_overlap_front: float = 0.6
    default_overlap_side: float = 0.4
    default_camera_mode: str = "wide"
    default_cell_size_factor: float = 0.5
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()