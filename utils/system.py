"""
Jazmín Nexus - Utilidades de Sistema
"""
import psutil
import asyncio
from datetime import datetime
from typing import Dict, Any


def get_system_metrics() -> Dict[str, Any]:
    """Obtener métricas actuales del sistema"""
    # CPU
    cpu_percent = psutil.cpu_percent(interval=0.5)
    cpu_count = psutil.cpu_count()
    cpu_freq = psutil.cpu_freq()
    
    # Memoria
    memory = psutil.virtual_memory()
    memory_percent = memory.percent
    memory_used_gb = round(memory.used / (1024**3), 2)
    memory_total_gb = round(memory.total / (1024**3), 2)
    memory_available_gb = round(memory.available / (1024**3), 2)
    
    # Disco
    disk = psutil.disk_usage('/')
    disk_percent = disk.percent
    disk_used_gb = round(disk.used / (1024**3), 2)
    disk_total_gb = round(disk.total / (1024**3), 2)
    disk_free_gb = round(disk.free / (1024**3), 2)
    
    # Red
    net_io = psutil.net_io_counters()
    
    # Procesos
    process_count = len(psutil.pids())
    
    # Uptime
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot_time
    uptime_str = str(uptime).split('.')[0]  # Remove microseconds
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "cpu": {
            "percent": cpu_percent,
            "cores": cpu_count,
            "frequency_mhz": cpu_freq.current if cpu_freq else None
        },
        "memory": {
            "percent": memory_percent,
            "used_gb": memory_used_gb,
            "total_gb": memory_total_gb,
            "available_gb": memory_available_gb
        },
        "disk": {
            "percent": disk_percent,
            "used_gb": disk_used_gb,
            "total_gb": disk_total_gb,
            "free_gb": disk_free_gb
        },
        "network": {
            "bytes_sent": net_io.bytes_sent,
            "bytes_recv": net_io.bytes_recv,
            "packets_sent": net_io.packets_sent,
            "packets_recv": net_io.packets_recv
        },
        "processes": process_count,
        "uptime": uptime_str,
        "uptime_seconds": int(uptime.total_seconds())
    }


def format_bytes(bytes_value: int) -> str:
    """Formatear bytes a unidades legibles"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024:
            return f"{bytes_value:.2f} {unit}"
        bytes_value /= 1024
    return f"{bytes_value:.2f} PB"


async def run_system_command(command: str, timeout: int = 60) -> Dict[str, Any]:
    """Ejecutar comando del sistema de forma segura"""
    import subprocess
    
    try:
        proc = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(),
            timeout=timeout
        )
        
        return {
            "success": proc.returncode == 0,
            "returncode": proc.returncode,
            "stdout": stdout.decode().strip(),
            "stderr": stderr.decode().strip()
        }
    except asyncio.TimeoutError:
        proc.kill()
        return {
            "success": False,
            "error": f"Timeout after {timeout}s"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }