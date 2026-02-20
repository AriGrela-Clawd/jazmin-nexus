"""
Jazmín Nexus - WebSocket Manager
"""
from typing import List, Dict, Any
from fastapi import WebSocket
import json
import asyncio
from datetime import datetime


class ConnectionManager:
    """Gestiona conexiones WebSocket"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.system_metrics_task = None
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"🔌 WebSocket conectado. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            print(f"🔌 WebSocket desconectado. Total: {len(self.active_connections)}")
    
    async def broadcast(self, message: Dict[str, Any]):
        """Enviar mensaje a todas las conexiones"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                disconnected.append(connection)
        
        # Limpiar conexiones muertas
        for conn in disconnected:
            self.disconnect(conn)
    
    async def send_personal_message(self, message: Dict[str, Any], websocket: WebSocket):
        """Enviar mensaje a una conexión específica"""
        try:
            await websocket.send_json(message)
        except:
            self.disconnect(websocket)


# Instancia global
manager = ConnectionManager()


async def metrics_broadcast_loop():
    """Loop para enviar métricas cada 5 segundos"""
    from utils.system import get_system_metrics
    
    while True:
        try:
            metrics = get_system_metrics()
            await manager.broadcast({
                "type": "metrics",
                "data": metrics,
                "timestamp": datetime.utcnow().isoformat()
            })
        except Exception as e:
            print(f"Error en metrics broadcast: {e}")
        
        await asyncio.sleep(5)  # Actualizar cada 5 segundos