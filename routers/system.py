"""
Jazmín Nexus - Router de Métricas del Sistema
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel

from models.database import get_db, SystemMetrics, Event
from utils.system import get_system_metrics

router = APIRouter(prefix="/api/system", tags=["system"])


class SystemMetricsResponse(BaseModel):
    id: int
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    memory_used_gb: Optional[float]
    memory_total_gb: Optional[float]
    timestamp: datetime
    
    class Config:
        from_attributes = True


class EventResponse(BaseModel):
    id: int
    type: str
    message: str
    severity: str
    timestamp: datetime
    acknowledged: bool
    source: Optional[str]
    
    class Config:
        from_attributes = True


@router.get("/metrics/current")
async def get_current_metrics():
    """Obtener métricas actuales del sistema"""
    return get_system_metrics()


@router.get("/metrics/history", response_model=List[SystemMetricsResponse])
async def get_metrics_history(
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """Obtener historial de métricas"""
    since = datetime.utcnow() - timedelta(hours=hours)
    
    metrics = db.query(SystemMetrics).filter(
        SystemMetrics.timestamp >= since
    ).order_by(SystemMetrics.timestamp.asc()).all()
    
    return metrics


@router.get("/metrics/summary")
async def get_metrics_summary(db: Session = Depends(get_db)):
    """Resumen de métricas (promedios, máximos, etc.)"""
    from sqlalchemy import func
    
    # Últimas 24 horas
    since = datetime.utcnow() - timedelta(hours=24)
    
    stats = db.query(
        func.avg(SystemMetrics.cpu_percent).label('avg_cpu'),
        func.max(SystemMetrics.cpu_percent).label('max_cpu'),
        func.avg(SystemMetrics.memory_percent).label('avg_memory'),
        func.max(SystemMetrics.memory_percent).label('max_memory'),
        func.avg(SystemMetrics.disk_percent).label('avg_disk')
    ).filter(SystemMetrics.timestamp >= since).first()
    
    return {
        "cpu": {
            "average": round(stats.avg_cpu, 2) if stats.avg_cpu else 0,
            "max": round(stats.max_cpu, 2) if stats.max_cpu else 0
        },
        "memory": {
            "average": round(stats.avg_memory, 2) if stats.avg_memory else 0,
            "max": round(stats.max_memory, 2) if stats.max_memory else 0
        },
        "disk": {
            "average": round(stats.avg_disk, 2) if stats.avg_disk else 0
        },
        "period_hours": 24
    }


@router.get("/events", response_model=List[EventResponse])
async def get_events(
    event_type: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = 50,
    unacknowledged_only: bool = False,
    db: Session = Depends(get_db)
):
    """Obtener eventos del sistema"""
    query = db.query(Event).order_by(Event.timestamp.desc())
    
    if event_type:
        query = query.filter(Event.type == event_type)
    if severity:
        query = query.filter(Event.severity == severity)
    if unacknowledged_only:
        query = query.filter(Event.acknowledged == False)
    
    return query.limit(limit).all()


@router.post("/events/{event_id}/acknowledge")
async def acknowledge_event(event_id: int, db: Session = Depends(get_db)):
    """Marcar evento como reconocido"""
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        return {"success": False, "error": "Evento no encontrado"}
    
    event.acknowledged = True
    db.commit()
    
    return {"success": True}


@router.post("/events/acknowledge-all")
async def acknowledge_all_events(db: Session = Depends(get_db)):
    """Marcar todos los eventos como reconocidos"""
    db.query(Event).filter(Event.acknowledged == False).update(
        {Event.acknowledged: True}
    )
    db.commit()
    
    return {"success": True, "message": "Todos los eventos marcados como reconocidos"}


@router.get("/events/stats")
async def get_event_stats(db: Session = Depends(get_db)):
    """Estadísticas de eventos"""
    from sqlalchemy import func
    
    # Por tipo
    by_type = db.query(
        Event.type,
        func.count(Event.id).label('count')
    ).group_by(Event.type).all()
    
    # Por severidad
    by_severity = db.query(
        Event.severity,
        func.count(Event.id).label('count')
    ).group_by(Event.severity).all()
    
    # No reconocidos
    unacknowledged = db.query(Event).filter(Event.acknowledged == False).count()
    
    return {
        "by_type": {t.type: t.count for t in by_type},
        "by_severity": {s.severity: s.count for s in by_severity},
        "unacknowledged": unacknowledged,
        "total": sum(t.count for t in by_type)
    }