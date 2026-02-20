#!/usr/bin/env python3
"""
Jazmín Nexus - Router de Tools (Herramientas CLI)
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from models.database import get_db, ToolExecution
from utils.system import run_system_command

router = APIRouter(prefix="/api/tools", tags=["tools"])


class ToolExecutionResponse(BaseModel):
    id: int
    tool_name: str
    command: str
    status: str
    started_at: datetime
    ended_at: Optional[datetime]
    output: Optional[str]
    error: Optional[str]
    user_triggered: bool
    
    class Config:
        from_attributes = True


class ToolRunRequest(BaseModel):
    args: str = ""
    async_execution: bool = False


# Catálogo de herramientas disponibles
AVAILABLE_TOOLS = {
    "transcribir": {
        "name": "Transcriptor de Audio",
        "description": "Transcribe archivos de audio usando Whisper",
        "command": "transcribir",
        "category": "media",
        "needs_args": True,
        "example_args": "audio.mp3"
    },
    "leer-pdf": {
        "name": "Lector de PDFs",
        "description": "Extrae texto de archivos PDF",
        "command": "leer-pdf",
        "category": "document",
        "needs_args": True,
        "example_args": "documento.pdf"
    },
    "jazmin-cleanup": {
        "name": "Limpieza del Sistema",
        "description": "Limpia archivos temporales y logs viejos",
        "command": "jazmin cleanup",
        "category": "system",
        "needs_args": False,
        "example_args": "--dry-run"
    },
    "memory_search": {
        "name": "Búsqueda en Memoria",
        "description": "Busca en la memoria de conversaciones",
        "command": "memory_search",
        "category": "memory",
        "needs_args": True,
        "example_args": "'tema a buscar'"
    },
    "clawd-status": {
        "name": "Estado de Clawdbot",
        "description": "Muestra el estado del sistema Clawdbot",
        "command": "clawdbot status",
        "category": "system",
        "needs_args": False,
        "example_args": ""
    },
    "cron-list": {
        "name": "Lista de Cron Jobs",
        "description": "Muestra los jobs programados",
        "command": "clawdbot cron list",
        "category": "system",
        "needs_args": False,
        "example_args": ""
    }
}


@router.get("/")
async def list_tools():
    """Listar herramientas disponibles"""
    return {
        "tools": [
            {
                "id": key,
                **tool
            }
            for key, tool in AVAILABLE_TOOLS.items()
        ]
    }


@router.get("/executions", response_model=List[ToolExecutionResponse])
async def get_executions(
    tool_name: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Obtener historial de ejecuciones"""
    query = db.query(ToolExecution).order_by(ToolExecution.started_at.desc())
    
    if tool_name:
        query = query.filter(ToolExecution.tool_name == tool_name)
    
    return query.limit(limit).all()


@router.post("/{tool_id}/run")
async def run_tool(
    tool_id: str,
    request: ToolRunRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Ejecutar una herramienta"""
    
    if tool_id not in AVAILABLE_TOOLS:
        raise HTTPException(status_code=404, detail=f"Herramienta {tool_id} no encontrada")
    
    tool = AVAILABLE_TOOLS[tool_id]
    
    # Construir comando
    command = tool["command"]
    if request.args:
        command = f"{command} {request.args}"
    
    # Crear registro de ejecución
    execution = ToolExecution(
        tool_name=tool_id,
        command=command,
        status="running",
        started_at=datetime.utcnow(),
        user_triggered=True
    )
    db.add(execution)
    db.commit()
    db.refresh(execution)
    
    if request.async_execution:
        # Ejecutar en background
        background_tasks.add_task(_execute_tool_async, execution.id, command, db)
        return {
            "success": True,
            "execution_id": execution.id,
            "status": "running",
            "message": f"Ejecutando {tool['name']} en background"
        }
    else:
        # Ejecutar sincrónicamente
        result = await _execute_tool_sync(execution.id, command, db)
        return result


async def _execute_tool_sync(execution_id: int, command: str, db: Session):
    """Ejecutar herramienta y esperar resultado"""
    import asyncio
    
    # Simular ejecución (en producción sería el comando real)
    await asyncio.sleep(1)
    
    execution = db.query(ToolExecution).filter(ToolExecution.id == execution_id).first()
    
    # Simular resultado exitoso
    execution.status = "completed"
    execution.output = f"Comando ejecutado: {command}\nSalida simulada..."
    execution.ended_at = datetime.utcnow()
    db.commit()
    
    return {
        "success": True,
        "execution_id": execution_id,
        "status": "completed",
        "output": execution.output,
        "duration_seconds": 1
    }


async def _execute_tool_async(execution_id: int, command: str, db: Session):
    """Ejecutar herramienta en background"""
    import asyncio
    
    await asyncio.sleep(5)
    
    execution = db.query(ToolExecution).filter(ToolExecution.id == execution_id).first()
    execution.status = "completed"
    execution.output = f"Completado en background: {command}"
    execution.ended_at = datetime.utcnow()
    db.commit()


@router.get("/executions/{execution_id}")
async def get_execution_status(execution_id: int, db: Session = Depends(get_db)):
    """Obtener estado de una ejecución"""
    execution = db.query(ToolExecution).filter(
        ToolExecution.id == execution_id
    ).first()
    
    if not execution:
        raise HTTPException(status_code=404, detail="Ejecución no encontrada")
    
    return execution


@router.get("/categories")
async def get_tool_categories():
    """Obtener categorías de herramientas"""
    categories = {}
    for key, tool in AVAILABLE_TOOLS.items():
        cat = tool["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append({"id": key, "name": tool["name"]})
    
    return {"categories": categories}
