#!/usr/bin/env python3
"""
Jazmín Nexus - Router de Proyectos
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from models.database import get_db, ProjectStatus

router = APIRouter(prefix="/api/projects", tags=["projects"])


class ProjectResponse(BaseModel):
    id: int
    name: str
    repo_url: Optional[str]
    description: Optional[str]
    status: str
    priority: int
    tags: Optional[str]
    open_issues: int
    open_prs: int
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProjectUpdateRequest(BaseModel):
    status: Optional[str] = None
    priority: Optional[int] = None
    description: Optional[str] = None


PROJECTS_CONFIG = {
    "jazmin-os": {
        "github": "AriGrela-Clawd/jazmin-os",
        "category": "core",
        "features": ["Dashboard", "Agent Management", "System Metrics"]
    },
    "memory-graph": {
        "github": "AriGrela-Clawd/memory-graph",
        "category": "memory",
        "features": ["Grafo de conocimiento", "Visualización D3", "Extracción de conceptos"]
    },
    "proactive-jazmin": {
        "github": "AriGrela-Clawd/proactive-jazmin",
        "category": "ai",
        "features": ["ML Predictivo", "Sugerencias", "Detección de patrones"]
    },
    "media-sample-lab": {
        "github": None,
        "category": "labs",
        "features": ["Gestión de muestras AV", "Tracking de equipos", "Metadatos técnicos"]
    }
}


@router.get("/", response_model=List[ProjectResponse])
async def list_projects(
    status: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Listar todos los proyectos"""
    query = db.query(ProjectStatus)
    
    if status:
        query = query.filter(ProjectStatus.status == status)
    
    projects = query.order_by(ProjectStatus.priority.desc()).all()
    
    # Enriquecer con datos de config
    result = []
    for p in projects:
        data = {
            "id": p.id,
            "name": p.name,
            "repo_url": p.repo_url,
            "description": p.description,
            "status": p.status,
            "priority": p.priority,
            "tags": p.tags,
            "open_issues": p.open_issues,
            "open_prs": p.open_prs,
            "updated_at": p.updated_at,
            "category": PROJECTS_CONFIG.get(p.name, {}).get("category", "other"),
            "features": PROJECTS_CONFIG.get(p.name, {}).get("features", [])
        }
        result.append(data)
    
    return result


@router.get("/{project_name}")
async def get_project(project_name: str, db: Session = Depends(get_db)):
    """Obtener detalles de un proyecto"""
    project = db.query(ProjectStatus).filter(
        ProjectStatus.name == project_name
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    config = PROJECTS_CONFIG.get(project_name, {})
    
    return {
        "project": project,
        "github": config.get("github"),
        "category": config.get("category", "other"),
        "features": config.get("features", []),
        "github_url": f"https://github.com/{config['github']}" if config.get("github") else None
    }


@router.put("/{project_name}")
async def update_project(
    project_name: str,
    update: ProjectUpdateRequest,
    db: Session = Depends(get_db)
):
    """Actualizar proyecto"""
    project = db.query(ProjectStatus).filter(
        ProjectStatus.name == project_name
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    
    if update.status:
        project.status = update.status
    if update.priority:
        project.priority = update.priority
    if update.description:
        project.description = update.description
    
    db.commit()
    db.refresh(project)
    
    return {"success": True, "project": project}


@router.get("/stats/overview")
async def get_projects_stats(db: Session = Depends(get_db)):
    """Estadísticas de proyectos"""
    from sqlalchemy import func
    
    total = db.query(ProjectStatus).count()
    active = db.query(ProjectStatus).filter(ProjectStatus.status == "active").count()
    paused = db.query(ProjectStatus).filter(ProjectStatus.status == "paused").count()
    
    total_issues = db.query(func.sum(ProjectStatus.open_issues)).scalar() or 0
    total_prs = db.query(func.sum(ProjectStatus.open_prs)).scalar() or 0
    
    # Por prioridad
    by_priority = db.query(
        ProjectStatus.priority,
        func.count(ProjectStatus.id).label('count')
    ).group_by(ProjectStatus.priority).all()
    
    return {
        "total": total,
        "active": active,
        "paused": paused,
        "archived": total - active - paused,
        "open_issues": int(total_issues),
        "open_prs": int(total_prs),
        "by_priority": {f"p{p.priority}": p.count for p in by_priority}
    }


@router.post("/sync-github")
async def sync_github_data(db: Session = Depends(get_db)):
    """Sincronizar datos con GitHub (simulado)"""
    # En una implementación real, esto usaría la API de GitHub
    # Por ahora, actualizamos timestamps
    
    for project in db.query(ProjectStatus).all():
        if project.repo_url and "github.com" in project.repo_url:
            # Simular actualización
            project.updated_at = datetime.utcnow()
    
    db.commit()
    
    return {
        "success": True,
        "message": "Datos sincronizados (simulado)",
        "synced_at": datetime.utcnow().isoformat()
    }
