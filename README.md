# Portal Backend

Backend FastAPI con PostgreSQL, JWT auth e supporto OIDC.

## Sviluppo Locale

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
./start.sh
```

## Docker

```bash
# Avvia backend + database
./start.sh

# Stop
docker stop portal-backend portal-backend-db
```

## API

- Base: http://localhost:8000
- Docs: http://localhost:8000/docs

## Estendibilità

1. Aggiungi modello in `app/db/models.py`
2. Crea schema in `app/schemas/`
3. Crea endpoint in `app/api/v1/endpoints/`
4. Registra in `app/api/v1/router.py`
