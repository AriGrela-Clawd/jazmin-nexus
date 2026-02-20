#!/usr/bin/env python3
"""
🌸 JAZMÍN NEXUS - Hub Integrador
Dashboard unificado para el ecosistema Jazmín

FastAPI + SQLite + WebSockets + Jinja2
"""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse

from config import get_settings
from models.database import engine, Base
from routers import agents, system, memory, projects, tools, insights
from utils.websocket import manager, metrics_broadcast_loop
from utils.system import get_system_metrics

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestión del ciclo de vida de la aplicación"""
    # Startup
    print("🌸 Jazmín Nexus iniciando...")
    
    # Crear tablas si no existen
    Base.metadata.create_all(bind=engine)
    print("✅ Base de datos inicializada")
    
    # Iniciar broadcast de métricas en background
    metrics_task = asyncio.create_task(metrics_broadcast_loop())
    print("📊 WebSocket metrics iniciado")
    
    yield
    
    # Shutdown
    metrics_task.cancel()
    print("🛑 Jazmín Nexus detenido")


# Crear aplicación FastAPI
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Hub integrador para el ecosistema Jazmín",
    lifespan=lifespan
)

# Templates y archivos estáticos
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Routers de API
app.include_router(agents.router)
app.include_router(system.router)
app.include_router(memory.router)
app.include_router(projects.router)
app.include_router(tools.router)
app.include_router(insights.router)


# ═══════════════════════════════════════════════════════════
# PÁGINAS PRINCIPALES
# ═══════════════════════════════════════════════════════════

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Dashboard principal"""
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "title": "Dashboard",
        "app_name": settings.app_name,
        "version": settings.app_version
    })


@app.get("/agents", response_class=HTMLResponse)
async def agents_page(request: Request):
    """Página de agentes"""
    return templates.TemplateResponse("agents.html", {
        "request": request,
        "title": "Agentes",
        "app_name": settings.app_name
    })


@app.get("/memory", response_class=HTMLResponse)
async def memory_page(request: Request):
    """Página de memoria/grafos"""
    return templates.TemplateResponse("memory.html", {
        "request": request,
        "title": "Memory Graph",
        "app_name": settings.app_name
    })


@app.get("/projects", response_class=HTMLResponse)
async def projects_page(request: Request):
    """Página de proyectos"""
    return templates.TemplateResponse("projects.html", {
        "request": request,
        "title": "Proyectos",
        "app_name": settings.app_name
    })


@app.get("/tools", response_class=HTMLResponse)
async def tools_page(request: Request):
    """Página de herramientas"""
    return templates.TemplateResponse("tools.html", {
        "request": request,
        "title": "Herramientas",
        "app_name": settings.app_name
    })


@app.get("/insights", response_class=HTMLResponse)
async def insights_page(request: Request):
    """Página de insights"""
    return templates.TemplateResponse("insights.html", {
        "request": request,
        "title": "Insights",
        "app_name": settings.app_name
    })


@app.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    """Página de configuración"""
    return templates.TemplateResponse("settings.html", {
        "request": request,
        "title": "Configuración",
        "app_name": settings.app_name
    })


# ═══════════════════════════════════════════════════════════
# WEBSOCKET
# ═══════════════════════════════════════════════════════════

@app.websocket("/ws/system")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket para métricas en tiempo real"""
    await manager.connect(websocket)
    
    # Enviar métricas iniciales
    metrics = get_system_metrics()
    await websocket.send_json({
        "type": "metrics",
        "data": metrics,
        "timestamp": metrics["timestamp"]
    })
    
    try:
        while True:
            # Esperar mensajes del cliente
            data = await websocket.receive_json()
            
            if data.get("action") == "ping":
                await websocket.send_json({"type": "pong"})
            elif data.get("action") == "get_metrics":
                metrics = get_system_metrics()
                await websocket.send_json({
                    "type": "metrics",
                    "data": metrics,
                    "timestamp": metrics["timestamp"]
                })
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)


# ═══════════════════════════════════════════════════════════
# API INFO
# ═══════════════════════════════════════════════════════════

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
        "timestamp": get_system_metrics()["timestamp"]
    }


@app.get("/api/info")
async def api_info():
    """Información de la API"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "endpoints": {
            "agents": "/api/agents",
            "system": "/api/system",
            "memory": "/api/memory",
            "projects": "/api/projects",
            "tools": "/api/tools",
            "insights": "/api/insights"
        },
        "websocket": "/ws/system"
    }


# ═══════════════════════════════════════════════════════════
# ERRORES
# ═══════════════════════════════════════════════════════════

@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handler para 404"""
    if request.url.path.startswith("/api/"):
        return JSONResponse(
            status_code=404,
            content={"error": "Endpoint no encontrado", "path": request.url.path}
        )
    return templates.TemplateResponse("404.html", {
        "request": request,
        "title": "404 - No encontrado",
        "app_name": settings.app_name
    }, status_code=404)


# ═══════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
