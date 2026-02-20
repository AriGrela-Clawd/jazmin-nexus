# 🌸 Jazmín Nexus - Hub Integrador

![Version](https://img.shields.io/badge/version-1.0.0-ff69b4)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-00a2ff)
![Python](https://img.shields.io/badge/Python-3.9+-blue)

> **Hub Integrador del Ecosistema Jazmín** - Dashboard unificado para gestionar agentes, memoria, proyectos y herramientas.

<p align="center">
  <img src="https://via.placeholder.com/800x400/1a1a2e/E8B4D9?text=Jazmín+Nexus+Dashboard" alt="Jazmín Nexus Dashboard" />
</p>

## ✨ Características

### 🎯 Dashboard Principal
- **Métricas en tiempo real** - CPU, RAM, Disco vía WebSockets
- **Estado de agentes** - Visualización de los 4 agentes nocturnos
- **Timeline de eventos** - Alertas y notificaciones
- **Auto-refresh** - Actualización automática cada 30 segundos

### 🤖 Gestión de Agentes
- 4 agentes configurables: Matutino, Creador, Ari, Integrador
- Historial de ejecuciones completo
- Ejecución manual desde la UI
- Logs y estadísticas de rendimiento

### 🧠 Grafo de Memoria
- Visualización D3.js interactiva
- Búsqueda semántica de nodos
- Conexiones entre conceptos, proyectos, ideas
- Timeline de memoria

### 📁 Proyectos
- Integración con repositorios GitHub
- Estado de issues y PRs
- Visualización de READMEs
- Priorización y tags

### 🛠️ Herramientas CLI
- Transcriptor de audio (Whisper)
- Lector de PDFs
- Job tracker
- Media lab

### 💡 Insights Proactive
- Sugerencias basadas en patrones
- Métricas de confianza
- Recomendaciones de productividad
- Categorización automática

## 🚀 Instalación

```bash
# Clonar o navegar al directorio
cd ~/clawd/proyectos/jazmin-nexus

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Inicializar base de datos
python3 init_db.py

# Iniciar servidor
./start.sh
```

## 📖 Uso

### Inicio rápido
```bash
# El script start.sh hace todo automáticamente
./start.sh
```

### Acceso
- **Dashboard**: http://localhost:8080
- **API Docs**: http://localhost:8080/docs

### Comandos CLI

```bash
# Drive (simulado)
jazmin-drive list
jazmin-drive upload archivo.pdf
jazmin-drive status

# Email
jazmin-email send --to "user@example.com" --subject "Hola" --body "Mensaje"
jazmin-email status

# Calendar
jazmin-calendar today
jazmin-calendar add "Reunión" "2024-02-25 14:00"
jazmin-calendar export events.ics
```

## 🏗️ Arquitectura

```
jazmin-nexus/
├── main.py                 # App FastAPI principal
├── config.py               # Configuración
├── init_db.py              # Inicialización de BD
├── start.sh                # Script de inicio
├── requirements.txt        # Dependencias
│
├── models/
│   └── database.py         # Modelos SQLAlchemy
│
├── routers/
│   ├── agents.py           # API de agentes
│   ├── system.py           # Métricas y eventos
│   ├── projects.py         # Gestión de proyectos
│   ├── memory.py           # Grafo de memoria
│   ├── insights.py         # Sugerencias proactive
│   └── tools.py            # Herramientas CLI
│
├── utils/
│   ├── system.py           # Métricas del sistema
│   └── websocket.py        # Gestión WebSockets
│
├── static/
│   ├── css/                # Estilos
│   ├── js/                 # Scripts
│   └── images/             # Imágenes
│
└── templates/
    ├── base.html           # Template base
    ├── dashboard.html      # Dashboard principal
    ├── agents.html         # Gestión de agentes
    ├── memory.html         # Visualización memoria
    ├── projects.html       # Lista de proyectos
    ├── tools.html          # Herramientas CLI
    ├── insights.html       # Panel de insights
    └── settings.html       # Configuración
```

## 🎨 Diseño

- **Tema**: Oscuro profesional
- **Paleta**: Rosas y violetas suaves (#E8B4D9, #C9A0DC)
- **Glassmorphism**: Efectos de transparencia
- **Responsive**: Adaptable a móviles
- **Animaciones**: Transiciones suaves

## 🔌 API Endpoints

### Agentes
- `GET /api/agents/` - Listar agentes
- `GET /api/agents/runs` - Historial de ejecuciones
- `POST /api/agents/{name}/run` - Ejecutar agente

### Sistema
- `GET /api/system/metrics/current` - Métricas actuales
- `GET /api/system/metrics/history` - Historial de métricas
- `GET /api/system/events` - Eventos del sistema

### Memoria
- `GET /api/memory/graph` - Grafo completo
- `GET /api/memory/search?q=` - Búsqueda semántica
- `GET /api/memory/nodes` - Listar nodos

### Proyectos
- `GET /api/projects/` - Listar proyectos
- `GET /api/projects/{id}` - Detalle de proyecto
- `GET /api/projects/{id}/readme` - README renderizado

### WebSocket
- `WS /ws/system` - Métricas en tiempo real

## 🗄️ Base de Datos

### Tablas
- `agent_runs` - Ejecuciones de agentes
- `system_metrics` - Métricas históricas
- `events` - Eventos del sistema
- `project_status` - Estado de proyectos
- `insights` - Sugerencias proactive
- `memory_nodes` - Nodos del grafo
- `memory_connections` - Conexiones entre nodos
- `tool_executions` - Ejecuciones de herramientas

## 🔮 Integraciones Futuras

| Integración | Estado | Descripción |
|------------|--------|-------------|
| Google Drive | 🚧 Simulado | Almacenamiento en la nube |
| Gmail | ✅ Funcional | Envío de emails vía sendmail |
| Calendar | ✅ Funcional | Calendario local + .ics |
| GitHub API | ⚙️ Parcial | Issues/PRs (token opcional) |
| Notion | ⏳ Pendiente | Sincronización de notas |
| Telegram | ⏳ Pendiente | Bot integrado |

## 📝 Roadmap

- [x] Dashboard con métricas en tiempo real
- [x] Visualización del grafo de memoria
- [x] Gestión de agentes
- [x] Integración de herramientas CLI
- [x] Sistema de insights
- [ ] Autenticación de usuarios
- [ ] Integración real con Google Drive
- [ ] Sync con Google Calendar
- [ ] App móvil PWA
- [ ] Dark/Light mode toggle

## 🤝 Contribución

Este proyecto es parte del ecosistema Jazmín, desarrollado por agentes autónomos.

## 📜 Licencia

MIT License - Ari Grela / Jazmín

---

<p align="center">
  <strong>🌸 Jazmín Nexus</strong> - Hecho con amor por el Agente Arquitecto
</p>