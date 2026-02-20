"""
Jazmín Nexus - Modelos de Base de Datos
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

from config import get_settings

settings = get_settings()

# Database setup
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class AgentRun(Base):
    """Registro de ejecuciones de agentes"""
    __tablename__ = "agent_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_name = Column(String(50), nullable=False, index=True)
    status = Column(String(20), default="running")  # running, completed, failed
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    output_summary = Column(Text, nullable=True)
    duration_seconds = Column(Integer, nullable=True)
    trigger_type = Column(String(20), default="cron")  # cron, manual, webhook


class SystemMetrics(Base):
    """Métricas del sistema en tiempo real"""
    __tablename__ = "system_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    cpu_percent = Column(Float, nullable=False)
    memory_percent = Column(Float, nullable=False)
    disk_percent = Column(Float, nullable=False)
    memory_used_gb = Column(Float, nullable=True)
    memory_total_gb = Column(Float, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)


class Event(Base):
    """Eventos del sistema"""
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(50), nullable=False)  # agent, system, user, alert
    message = Column(Text, nullable=False)
    severity = Column(String(20), default="info")  # info, warning, error, critical
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    acknowledged = Column(Boolean, default=False)
    source = Column(String(50), nullable=True)


class ProjectStatus(Base):
    """Estado de proyectos"""
    __tablename__ = "project_status"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    repo_url = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)
    last_commit = Column(String(40), nullable=True)
    last_commit_date = Column(DateTime, nullable=True)
    status = Column(String(20), default="active")  # active, paused, archived
    priority = Column(Integer, default=1)  # 1-5
    tags = Column(String(255), nullable=True)
    readme_content = Column(Text, nullable=True)
    open_issues = Column(Integer, default=0)
    open_prs = Column(Integer, default=0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Insight(Base):
    """Sugerencias y insights proactive"""
    __tablename__ = "insights"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(50), nullable=False)  # productivity, system, project, creative
    message = Column(Text, nullable=False)
    confidence = Column(Float, default=0.5)  # 0.0 - 1.0
    created_at = Column(DateTime, default=datetime.utcnow)
    acknowledged = Column(Boolean, default=False)
    action_taken = Column(String(255), nullable=True)


class MemoryNode(Base):
    """Nodos del grafo de memoria"""
    __tablename__ = "memory_nodes"
    
    id = Column(Integer, primary_key=True, index=True)
    node_id = Column(String(100), unique=True, nullable=False)
    node_type = Column(String(50), nullable=False)  # concept, event, project, person, idea
    content = Column(Text, nullable=False)
    tags = Column(String(255), nullable=True)
    importance = Column(Integer, default=1)  # 1-5
    created_at = Column(DateTime, default=datetime.utcnow)
    last_accessed = Column(DateTime, default=datetime.utcnow)
    connections_count = Column(Integer, default=0)


class MemoryConnection(Base):
    """Conexiones entre nodos de memoria"""
    __tablename__ = "memory_connections"
    
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String(100), nullable=False, index=True)
    target_id = Column(String(100), nullable=False, index=True)
    relation_type = Column(String(50), nullable=False)  # related, depends, inspired, similar
    strength = Column(Float, default=1.0)  # 0.0 - 1.0
    created_at = Column(DateTime, default=datetime.utcnow)


class ToolExecution(Base):
    """Ejecuciones de herramientas CLI"""
    __tablename__ = "tool_executions"
    
    id = Column(Integer, primary_key=True, index=True)
    tool_name = Column(String(100), nullable=False)
    command = Column(Text, nullable=False)
    status = Column(String(20), default="running")
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    output = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    user_triggered = Column(Boolean, default=False)


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()