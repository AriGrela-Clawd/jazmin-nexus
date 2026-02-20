#!/usr/bin/env python3
"""
Jazmín Nexus - Router de Insights (Sugerencias Proactive)
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from models.database import get_db, Insight

router = APIRouter(prefix="/api/insights", tags=["insights"])


class InsightResponse(BaseModel):
    id: int
    category: str
    message: str
    confidence: float
    created_at: datetime
    acknowledged: bool
    action_taken: Optional[str]
    
    class Config:
        from_attributes = True


class InsightAcknowledgeRequest(BaseModel):
    action_taken: Optional[str] = None


INSIGHT_CATEGORIES = {
    "productivity": {
        "name": "Productividad",
        "icon": "⚡",
        "description": "Sugerencias para mejorar tu flujo de trabajo"
    },
    "system": {
        "name": "Sistema",
        "icon": "🔧",
        "description": "Alertas y recomendaciones del sistema"
    },
    "project": {
        "name": "Proyectos",
        "icon": "📁",
        "description": "Recomendaciones sobre tus proyectos"
    },
    "creative": {
        "name": "Creatividad",
        "icon": "💡",
        "description": "Ideas y sugerencias creativas"
    },
    "learning": {
        "name": "Aprendizaje",
        "icon": "📚",
        "description": "Oportunidades de aprendizaje"
    }
}


@router.get("/", response_model=List[InsightResponse])
async def get_insights(
    category: Optional[str] = None,
    min_confidence: float = 0.0,
    unacknowledged_only: bool = False,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Obtener insights/sugerencias"""
    query = db.query(Insight).filter(Insight.confidence >= min_confidence)
    
    if category:
        query = query.filter(Insight.category == category)
    if unacknowledged_only:
        query = query.filter(Insight.acknowledged == False)
    
    insights = query.order_by(
        Insight.acknowledged.asc(),
        Insight.confidence.desc(),
        Insight.created_at.desc()
    ).limit(limit).all()
    
    return insights


@router.get("/feed")
async def get_insights_feed(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Obtener feed de insights prioritarios"""
    insights = db.query(Insight).filter(
        Insight.acknowledged == False
    ).order_by(
        Insight.confidence.desc()
    ).limit(limit).all()
    
    return {
        "insights": [
            {
                "id": i.id,
                "category": i.category,
                "category_info": INSIGHT_CATEGORIES.get(i.category, {}),
                "message": i.message,
                "confidence": i.confidence,
                "confidence_label": _get_confidence_label(i.confidence),
                "created_at": i.created_at,
                "time_ago": _time_ago(i.created_at)
            }
            for i in insights
        ],
        "unacknowledged_count": len(insights)
    }


@router.post("/{insight_id}/acknowledge")
async def acknowledge_insight(
    insight_id: int,
    request: InsightAcknowledgeRequest,
    db: Session = Depends(get_db)
):
    """Marcar insight como reconocido"""
    insight = db.query(Insight).filter(Insight.id == insight_id).first()
    if not insight:
        raise HTTPException(status_code=404, detail="Insight no encontrado")
    
    insight.acknowledged = True
    if request.action_taken:
        insight.action_taken = request.action_taken
    
    db.commit()
    
    return {"success": True, "message": "Insight marcado como reconocido"}


@router.post("/{insight_id}/dismiss")
async def dismiss_insight(insight_id: int, db: Session = Depends(get_db)):
    """Descartar insight"""
    insight = db.query(Insight).filter(Insight.id == insight_id).first()
    if not insight:
        raise HTTPException(status_code=404, detail="Insight no encontrado")
    
    insight.acknowledged = True
    insight.action_taken = "dismissed"
    db.commit()
    
    return {"success": True, "message": "Insight descartado"}


@router.get("/stats")
async def get_insights_stats(db: Session = Depends(get_db)):
    """Estadísticas de insights"""
    from sqlalchemy import func
    
    total = db.query(Insight).count()
    unacknowledged = db.query(Insight).filter(Insight.acknowledged == False).count()
    acknowledged = total - unacknowledged
    
    # Por categoría
    by_category = db.query(
        Insight.category,
        func.count(Insight.id).label('count'),
        func.avg(Insight.confidence).label('avg_confidence')
    ).group_by(Insight.category).all()
    
    # High confidence insights
    high_confidence = db.query(Insight).filter(
        Insight.confidence >= 0.8,
        Insight.acknowledged == False
    ).count()
    
    return {
        "total": total,
        "unacknowledged": unacknowledged,
        "acknowledged": acknowledged,
        "high_confidence_pending": high_confidence,
        "by_category": [
            {
                "category": c.category,
                "category_info": INSIGHT_CATEGORIES.get(c.category, {}),
                "count": c.count,
                "avg_confidence": round(c.avg_confidence, 2) if c.avg_confidence else 0
            }
            for c in by_category
        ]
    }


@router.get("/categories")
async def get_categories():
    """Obtener categorías disponibles"""
    return {"categories": INSIGHT_CATEGORIES}


@router.post("/generate")
async def generate_insight(
    category: str,
    message: str,
    confidence: float = 0.5,
    db: Session = Depends(get_db)
):
    """Generar un nuevo insight (para el sistema proactive)"""
    if category not in INSIGHT_CATEGORIES:
        raise HTTPException(status_code=400, detail="Categoría inválida")
    
    insight = Insight(
        category=category,
        message=message,
        confidence=min(max(confidence, 0.0), 1.0),
        created_at=datetime.utcnow()
    )
    db.add(insight)
    db.commit()
    db.refresh(insight)
    
    return {"success": True, "insight": insight}


def _get_confidence_label(confidence: float) -> str:
    """Convertir confianza numérica a etiqueta"""
    if confidence >= 0.9:
        return "Muy Alta"
    elif confidence >= 0.7:
        return "Alta"
    elif confidence >= 0.5:
        return "Media"
    else:
        return "Baja"


def _time_ago(dt: datetime) -> str:
    """Convertir datetime a 'hace X tiempo'"""
    from datetime import datetime
    now = datetime.utcnow()
    diff = now - dt
    
    seconds = diff.total_seconds()
    if seconds < 60:
        return "hace un momento"
    elif seconds < 3600:
        return f"hace {int(seconds // 60)} min"
    elif seconds < 86400:
        return f"hace {int(seconds // 3600)} h"
    else:
        return f"hace {int(seconds // 86400)} d"
