#!/bin/bash

echo "🚀 Starting Portal Backend with Docker..."

if [ ! -f ".env" ]; then
    echo "⚠️  File .env non trovato, copio da .env.example..."
    cp .env.example .env
    echo "⚠️  Configura il file .env prima di usare in produzione!"
fi

docker-compose up -d

echo ""
echo "✅ Backend avviato!"
echo ""
echo "🌐 URLs:"
echo "   API: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo "   Database: postgresql://portal:portal@localhost:5432/portal_db"
echo ""
echo "📊 Comandi utili:"
echo "   Logs: docker-compose logs -f backend"
echo "   Stop: docker-compose down"
echo "   Restart: docker-compose restart backend"
