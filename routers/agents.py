"""
Jazmín Nexus - Router de Agentes
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from models.database import get_db, AgentRun, Event
from utils.system import run_system_command

router = APIRouter(prefix="/api/agents", tags=["agents"])


class AgentRunResponse(BaseModel):
    id: int
    agent_name: str
    status: str
    started_at: datetime
    ended_at: Optional[datetime]
    output_summary: Optional[str]
    duration_seconds: Optional[int]
    trigger_type: str
    
    class Config:
        from_attributes = True


class AgentTriggerRequest(BaseModel):
    trigger_type: str = "manual"


AGENTS_CONFIG = {
    "matutino": {
        "name": "Agente Matutino",
        "cron": "0 11 * * *",
        "description": "Reporte diario con clima, Twitter, laburos e ideas",
        "command": "echo 'Ejecutando agente matutino...'"
    },
    "creador": {
        "name": "Agente Creador",
        "cron": "0 3 * * *",
        "description": "Crea herramientas para el sistema",
        "command": "echo 'Ejecutando agente creador...'"
    },
    "ari": {
        "name": "Agente Ari",
        "cron": "0 4 * * *",
        "description": "Proyectos personales de Ari",
        "command": "echo 'Ejecutando agente Ari...'"
    },
    "integrador": {
        "name": "Agente Integrador",
        "cron": "0 */6 * * *",
        "description": "Integración y sincronización",
        "command": "echo 'Ejecutando agente integrador...'"
    }
}


@router.get("/", response_model=List[dict])
async def list_agents():
    """Listar todos los agentes y su configuración"""
    return [
        {
            "id": key,
            "name": config["name"],
            "cron": config["cron"],
            "description": config["description"],
            "status": "active"
        }
        for key, config in AGENTS_CONFIG.items()
    ]


@router.get("/runs", response_model=List[AgentRunResponse])
async def get_agent_runs(
    agent_name: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Obtener historial de ejecuciones de agentes"""
    query = db.query(AgentRun).order_by(AgentRun.started_at.desc())
    
    if agent_name:
        query = query.filter(AgentRun.agent_name.contains(agent_name))
    
    return query.limit(limit).all()


@router.get("/runs/latest")
async def get_latest_runs(db: Session = Depends(get_db)):
    """Obtener última ejecución de cada agente"""
    from sqlalchemy import func
    
    subquery = db.query(
        AgentRun.agent_name,
        func.max(AgentRun.started_at).label('max_date')
    ).group_by(AgentRun.agent_name).subquery()
    
    results = db.query(AgentRun).join(
        subquery,
        (AgentRun.agent_name == subquery.c.agent_name) &
        (AgentRun.started_at == subquery.c.max_date)
    ).all()
    
    return {
        "agents": [
            {
                "name": r.agent_name,
                "status": r.status,
                "started_at": r.started_at,
                "ended_at": r.ended_at,
                "duration": r.duration_seconds,
                "summary": r.output_summary
            }
            for r in results
        ]
    }


@router.post("/{agent_name}/run")
async def run_agent(
    agent_name: str,
    request: AgentTriggerRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Ejecutar un agente manualmente"""
    
    if agent_name not in AGENTS_CONFIG:
        raise HTTPException(status_code=404, detail=f"Agente {agent_name} no encontrado")
    
    # Crear registro de ejecución
    run = AgentRun(
        agent_name=f"agente-{agent_name}",
        status="running",
        trigger_type=request.trigger_type,
        started_at=datetime.utcnow()
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    
    # Ejecutar en background (simulado por ahora)
    background_tasks.add_task(_execute_agent_task, agent_name, run.id)
    
    # Registrar evento
    event = Event(
        type="agent",
        message=f"Agente {agent_name} iniciado manualmente",
        severity="info",
        source="web"
    )
    db.add(event)
    db.commit()
    
    return {
        "success": True,
        "message": f"Agente {agent_name} iniciado",
        "run_id": run.id
    }


async def _execute_agent_task(agent_name: str, run_id: int):
    """Tarea en background para ejecutar agente"""
    # Simulación - en producción esto ejecutaría el agente real
    import asyncio
    await asyncio.sleep(5)  # Simular trabajo
    
    # Aquí se actualizaría la base de datos con el resultado


@router.get("/status")
async def get_agents_status(db: Session = Depends(get_db)):
    """Obtener estado resumido de todos los agentes"""
    from sqlalchemy import func
    
    # Contar por estado
    status_counts = db.query(
        AgentRun.status,
        func.count(AgentRun.id).label('count')
    ).group_by(AgentRun.status).all()
    
    # Ejecuciones últimas 24h
    last_24h = db.query(AgentRun).filter(
        AgentRun.started_at >= datetime.utcnow().replace(hour=0, minute=0, second=0)
    ).count()
    
    return {
        "status_counts": {s.status: s.count for s in status_counts},
        "runs_last_24h": last_24h,
        "total_agents": len(AGENTS_CONFIG)
    }