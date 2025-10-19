#!/bin/bash

echo "🔧 Setup Portal Backend (Development Mode)"
echo ""

if [ ! -f ".env" ]; then
    echo "📝 Creazione file .env..."
    cp .env.example .env
fi

if [ ! -d "venv" ]; then
    echo "📦 Creazione virtual environment..."
    python3 -m venv venv
fi

echo "🔌 Attivazione virtual environment..."
source venv/bin/activate

echo "📥 Installazione dipendenze..."
pip install -r requirements.txt

echo ""
echo "✅ Setup completato!"
echo ""
echo "🚀 Per avviare in modalità sviluppo:"
echo "   source venv/bin/activate"
echo "   ./dev.sh"
echo ""
echo "🐳 Per avviare con Docker:"
echo "   ./start.sh"
