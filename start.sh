#!/bin/bash
# Jazmín Nexus - Script de inicio

set -e

echo "🌸 JAZMÍN NEXUS - Hub Integrador"
echo "═══════════════════════════════════════"

# Verificar entorno
if [ ! -d "venv" ]; then
    echo "📦 Creando entorno virtual..."
    python3 -m venv venv
fi

echo "✅ Activando entorno virtual..."
source venv/bin/activate

echo "📥 Instalando dependencias..."
pip install -q -r requirements.txt

# Inicializar base de datos si no existe
if [ ! -f "jazmin_nexus.db" ]; then
    echo "🗄️  Inicializando base de datos..."
    python3 init_db.py
fi

echo ""
echo "🚀 Iniciando servidor..."
echo "   URL: http://localhost:8080"
echo "   Presiona Ctrl+C para detener"
echo ""

uvicorn main:app --host 0.0.0.0 --port 8080 --reload