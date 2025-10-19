#!/bin/bash

echo "🚀 Starting Portal Backend (Development Mode)..."

if [ ! -f ".env" ]; then
    echo "⚠️  File .env non trovato!"
    exit 1
fi

if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment non trovato! Esegui ./setup.sh prima."
    exit 1
fi

source venv/bin/activate

echo "📡 Avvio server di sviluppo..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
