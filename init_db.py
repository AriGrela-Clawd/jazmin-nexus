#!/usr/bin/env python3
"""
Jazmín Nexus - Inicialización de Base de Datos
"""
from datetime import datetime, timedelta
from models.database import (
    Base, engine, SessionLocal,
    AgentRun, SystemMetrics, Event, ProjectStatus, 
    Insight, MemoryNode, MemoryConnection, ToolExecution
)


def init_database():
    """Crear tablas y datos de demo"""
    print("🗄️  Inicializando base de datos Jazmín Nexus...")
    
    # Crear tablas
    Base.metadata.create_all(bind=engine)
    print("✅ Tablas creadas")
    
    db = SessionLocal()
    
    try:
        # Datos de ejemplo para AgentRuns
        agents = [
            ("agente-matutino", "completed", 45, "Reporte diario generado"),
            ("agente-creador", "completed", 120, "Herramienta cleanup creada"),
            ("agente-ari", "completed", 95, "Análisis de LinkedIn"),
            ("agente-integrador", "failed", 30, "Error de conexión"),
            ("agente-matutino", "completed", 42, "Reporte diario generado"),
            ("agente-creador", "running", None, None),
        ]
        
        for i, (name, status, duration, summary) in enumerate(agents):
            started = datetime.utcnow() - timedelta(hours=i*4)
            ended = started + timedelta(seconds=duration) if duration else None
            
            run = AgentRun(
                agent_name=name,
                status=status,
                started_at=started,
                ended_at=ended,
                duration_seconds=duration,
                output_summary=summary,
                trigger_type="cron" if i > 0 else "manual"
            )
            db.add(run)
        
        # Métricas del sistema (últimas 24h)
        for i in range(24):
            metric = SystemMetrics(
                cpu_percent=20 + (i % 15) + (5 if i % 4 == 0 else 0),
                memory_percent=45 + (i % 20),
                disk_percent=65,
                memory_used_gb=8.5 + (i % 3),
                memory_total_gb=32.0,
                timestamp=datetime.utcnow() - timedelta(hours=i)
            )
            db.add(metric)
        
        # Eventos recientes
        events = [
            ("agent", "Agente Matutino completó ejecución", "info", "cron"),
            ("system", "CPU usage spike detected", "warning", "monitor"),
            ("user", "Dashboard accedido", "info", "web"),
            ("agent", "Agente Creador iniciado", "info", "cron"),
            ("alert", "Disco al 65% de capacidad", "warning", "monitor"),
            ("system", "Backup completado", "info", "backup"),
        ]
        
        for i, (etype, msg, severity, source) in enumerate(events):
            event = Event(
                type=etype,
                message=msg,
                severity=severity,
                source=source,
                timestamp=datetime.utcnow() - timedelta(minutes=i*30),
                acknowledged=i < 2
            )
            db.add(event)
        
        # Proyectos
        projects = [
            {
                "name": "jazmin-os",
                "repo_url": "https://github.com/arigrela/jazmin-os",
                "description": "Sistema operativo conversacional para Clawdbot",
                "status": "active",
                "priority": 5,
                "tags": "core,ai,system",
                "open_issues": 3,
                "open_prs": 1
            },
            {
                "name": "jazmin-memory-graph",
                "repo_url": "https://github.com/arigrela/jazmin-memory-graph",
                "description": "Grafo semántico de memoria a largo plazo",
                "status": "active",
                "priority": 4,
                "tags": "memory,ai,graph",
                "open_issues": 5,
                "open_prs": 0
            },
            {
                "name": "jazmin-proactive",
                "repo_url": "https://github.com/arigrela/jazmin-proactive",
                "description": "Agente de sugerencias proactive",
                "status": "active",
                "priority": 4,
                "tags": "ai,agent,ml",
                "open_issues": 2,
                "open_prs": 2
            },
            {
                "name": "jazmin-labs",
                "repo_url": "https://github.com/arigrela/jazmin-labs",
                "description": "Laboratorio de experimentos",
                "status": "paused",
                "priority": 2,
                "tags": "experiments,rnd",
                "open_issues": 8,
                "open_prs": 0
            }
        ]
        
        for proj in projects:
            project = ProjectStatus(**proj)
            db.add(project)
        
        # Insights
        insights_data = [
            ("productivity", "Has completado 3 tareas seguidas antes de las 10am. ¿Quieres que bloquee esta hora para trabajo profundo?", 0.85),
            ("system", "El agente Creador falló 2 veces esta semana. Considerar revisar dependencias.", 0.75),
            ("project", "El proyecto jazmin-labs no tiene actividad hace 15 días.", 0.60),
            ("creative", "Basado en tus búsquedas recientes, ¿quiero explorar herramientas de automatización de video?", 0.70),
            ("productivity", "Patrón detectado: Productividad alta los lunes por la mañana.", 0.80),
        ]
        
        for i, (cat, msg, conf) in enumerate(insights_data):
            insight = Insight(
                category=cat,
                message=msg,
                confidence=conf,
                created_at=datetime.utcnow() - timedelta(hours=i*3),
                acknowledged=i == 0
            )
            db.add(insight)
        
        # Nodos de memoria
        memory_nodes = [
            ("concept-fastapi", "concept", "FastAPI framework para APIs async", "tech,backend", 5),
            ("concept-websockets", "concept", "WebSockets para tiempo real", "tech,realtime", 4),
            ("project-nexus", "project", "Jazmín Nexus - Hub integrador", "project,core", 5),
            ("idea-memory-viz", "idea", "Visualización 3D del grafo de memoria", "idea,viz,ui", 4),
            ("person-ari", "person", "Ari Grela - Creator", "person,ari", 5),
            ("event-nexus-start", "event", "Inicio del proyecto Nexus", "event,milestone", 5),
            ("concept-sqlalchemy", "concept", "SQLAlchemy ORM para Python", "tech,database", 4),
            ("idea-agent-swarm", "idea", "Swarm de agentes colaborativos", "idea,ai,agents", 3),
        ]
        
        for node_id, ntype, content, tags, importance in memory_nodes:
            node = MemoryNode(
                node_id=node_id,
                node_type=ntype,
                content=content,
                tags=tags,
                importance=importance
            )
            db.add(node)
        
        # Conexiones de memoria
        connections = [
            ("project-nexus", "concept-fastapi", "depends", 1.0),
            ("project-nexus", "concept-websockets", "depends", 0.9),
            ("project-nexus", "concept-sqlalchemy", "depends", 0.8),
            ("project-nexus", "event-nexus-start", "related", 1.0),
            ("idea-memory-viz", "project-nexus", "inspired", 0.7),
            ("concept-websockets", "concept-fastapi", "related", 0.8),
            ("person-ari", "project-nexus", "related", 1.0),
            ("idea-agent-swarm", "concept-fastapi", "depends", 0.6),
        ]
        
        for source, target, rel_type, strength in connections:
            conn = MemoryConnection(
                source_id=source,
                target_id=target,
                relation_type=rel_type,
                strength=strength
            )
            db.add(conn)
        
        # Actualizar conteos de conexiones
        for node in db.query(MemoryNode).all():
            count = db.query(MemoryConnection).filter(
                (MemoryConnection.source_id == node.node_id) | 
                (MemoryConnection.target_id == node.node_id)
            ).count()
            node.connections_count = count
        
        # Tool executions
        tools = [
            ("transcribir", "transcribir audio.mp3", "completed", "Texto transcrito exitosamente"),
            ("leer-pdf", "leer-pdf documento.pdf", "completed", "PDF procesado"),
            ("jazmin-cleanup", "jazmin cleanup --dry-run", "completed", "Limpieza simulada"),
            ("memory_search", "memory_search 'proyecto nexus'", "completed", "3 resultados encontrados"),
        ]
        
        for i, (tool, cmd, status, output) in enumerate(tools):
            execution = ToolExecution(
                tool_name=tool,
                command=cmd,
                status=status,
                output=output,
                started_at=datetime.utcnow() - timedelta(hours=i),
                ended_at=datetime.utcnow() - timedelta(hours=i) + timedelta(seconds=30),
                user_triggered=i % 2 == 0
            )
            db.add(execution)
        
        db.commit()
        print("✅ Datos de demo insertados")
        print("🌸 Base de datos lista!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_database()