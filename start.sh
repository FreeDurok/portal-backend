#!/bin/bash
echo "🚀 Starting Backend..."

# Check if running in Docker context or local
if [ -f "/.dockerenv" ]; then
    # Inside Docker
    uvicorn app.main:app --host 0.0.0.0 --port 8000
else
    # Local development
    if [ ! -d "venv" ]; then
        echo "⚠️  Virtual environment non trovato. Esegui prima:"
        echo "   python -m venv venv"
        echo "   source venv/bin/activate"
        echo "   pip install -r requirements.txt"
        exit 1
    fi
    
    source venv/bin/activate
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
fi
