#!/usr/bin/env python3
"""
Jazmín Nexus - Router de Memoria (Grafo de Conocimiento)
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from models.database import get_db, MemoryNode, MemoryConnection

router = APIRouter(prefix="/api/memory", tags=["memory"])


class MemoryNodeResponse(BaseModel):
    id: int
    node_id: str
    node_type: str
    content: str
    tags: Optional[str]
    importance: int
    created_at: datetime
    last_accessed: datetime
    connections_count: int
    
    class Config:
        from_attributes = True


class MemoryConnectionResponse(BaseModel):
    id: int
    source_id: str
    target_id: str
    relation_type: str
    strength: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class MemoryGraphResponse(BaseModel):
    nodes: List[dict]
    links: List[dict]


@router.get("/nodes", response_model=List[MemoryNodeResponse])
async def get_nodes(
    node_type: Optional[str] = None,
    search: Optional[str] = None,
    min_importance: int = 1,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Obtener nodos de memoria"""
    query = db.query(MemoryNode).filter(MemoryNode.importance >= min_importance)
    
    if node_type:
        query = query.filter(MemoryNode.node_type == node_type)
    if search:
        query = query.filter(MemoryNode.content.contains(search))
    
    nodes = query.order_by(MemoryNode.importance.desc()).limit(limit).all()
    
    # Actualizar último acceso
    for node in nodes:
        node.last_accessed = datetime.utcnow()
    db.commit()
    
    return nodes


@router.get("/nodes/{node_id}")
async def get_node(node_id: str, db: Session = Depends(get_db)):
    """Obtener un nodo específico con sus conexiones"""
    node = db.query(MemoryNode).filter(MemoryNode.node_id == node_id).first()
    if not node:
        raise HTTPException(status_code=404, detail="Nodo no encontrado")
    
    # Obtener conexiones
    connections = db.query(MemoryConnection).filter(
        (MemoryConnection.source_id == node_id) |
        (MemoryConnection.target_id == node_id)
    ).all()
    
    # Actualizar último acceso
    node.last_accessed = datetime.utcnow()
    db.commit()
    
    return {
        "node": node,
        "connections": connections,
        "related_nodes": list(set(
            [c.source_id for c in connections if c.source_id != node_id] +
            [c.target_id for c in connections if c.target_id != node_id]
        ))
    }


@router.get("/graph", response_model=MemoryGraphResponse)
async def get_graph_data(
    limit: int = 100,
    min_strength: float = 0.5,
    db: Session = Depends(get_db)
):
    """Obtener datos del grafo para visualización D3.js"""
    nodes = db.query(MemoryNode).limit(limit).all()
    
    node_ids = [n.node_id for n in nodes]
    
    connections = db.query(MemoryConnection).filter(
        MemoryConnection.strength >= min_strength,
        MemoryConnection.source_id.in_(node_ids),
        MemoryConnection.target_id.in_(node_ids)
    ).all()
    
    return {
        "nodes": [
            {
                "id": n.node_id,
                "type": n.node_type,
                "content": n.content[:100] + "..." if len(n.content) > 100 else n.content,
                "importance": n.importance,
                "tags": n.tags.split(",") if n.tags else []
            }
            for n in nodes
        ],
        "links": [
            {
                "source": c.source_id,
                "target": c.target_id,
                "type": c.relation_type,
                "strength": c.strength
            }
            for c in connections
        ]
    }


@router.get("/stats")
async def get_memory_stats(db: Session = Depends(get_db)):
    """Estadísticas del grafo de memoria"""
    from sqlalchemy import func
    
    total_nodes = db.query(MemoryNode).count()
    total_connections = db.query(MemoryConnection).count()
    
    # Por tipo
    by_type = db.query(
        MemoryNode.node_type,
        func.count(MemoryNode.id).label('count')
    ).group_by(MemoryNode.node_type).all()
    
    # Nodos más conectados
    top_nodes = db.query(MemoryNode).order_by(
        MemoryNode.connections_count.desc()
    ).limit(10).all()
    
    return {
        "total_nodes": total_nodes,
        "total_connections": total_connections,
        "by_type": {t.node_type: t.count for t in by_type},
        "most_connected": [
            {"id": n.node_id, "content": n.content[:50], "connections": n.connections_count}
            for n in top_nodes
        ],
        "density": round(total_connections / max(total_nodes * (total_nodes - 1) / 2, 1), 4) if total_nodes > 1 else 0
    }


@router.get("/search")
async def search_memory(
    q: str,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """Búsqueda semántica simple (por contenido y tags)"""
    nodes = db.query(MemoryNode).filter(
        (MemoryNode.content.contains(q)) |
        (MemoryNode.tags.contains(q))
    ).limit(limit).all()
    
    return {
        "query": q,
        "results": [
            {
                "id": n.node_id,
                "type": n.node_type,
                "content": n.content,
                "tags": n.tags,
                "importance": n.importance
            }
            for n in nodes
        ],
        "total": len(nodes)
    }


@router.get("/timeline")
async def get_memory_timeline(
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Timeline de memoria por fecha"""
    from sqlalchemy import func
    
    since = datetime.utcnow() - datetime.timedelta(days=days)
    
    timeline = db.query(
        func.date(MemoryNode.created_at).label('date'),
        func.count(MemoryNode.id).label('count')
    ).filter(
        MemoryNode.created_at >= since
    ).group_by(func.date(MemoryNode.created_at)).order_by('date').all()
    
    return {
        "timeline": [
            {"date": str(t.date), "count": t.count}
            for t in timeline
        ],
        "period_days": days
    }
