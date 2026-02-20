"""
Jazmín Nexus - Configuración
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Configuración de la aplicación"""
    app_name: str = "Jazmín Nexus"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # Database
    database_url: str = "sqlite:///./jazmin_nexus.db"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8080
    
    # Paths
    base_path: str = "/home/arigrela/clawd"
    tools_path: str = "/home/arigrela/clawd/tools"
    projects_path: str = "/home/arigrela/clawd/proyectos_ari"
    memory_path: str = "/home/arigrela/clawd/memory"
    
    # GitHub (opcional)
    github_token: str = ""
    
    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()