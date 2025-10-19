# Portal Backend

FastAPI backend with PostgreSQL, JWT authentication and OIDC support.

> **Note**: This backend works with [portal-frontend](https://github.com/YOUR_USERNAME/portal-frontend). Clone both repos in the same parent folder for full stack mode.

## Features

- 🚀 FastAPI with async support
- 🔐 JWT authentication
- 🗄️ PostgreSQL database
- 🐳 Docker with hot-reload
- 📝 Auto-generated API docs

## Quick Start

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/portal-backend.git
cd portal-backend

# Using Docker (recommended)
docker compose -f docker-compose.dev.yml --profile backend up

# Or local development
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Docker Profiles

- `backend`: Backend + Database only
- `full`: Backend + Frontend + Database (requires frontend in `../portal-frontend`)

```bash
# Backend only
./start-dev.sh

# Full stack (both repos needed)
docker compose -f docker-compose.dev.yml --profile full up
```

## Data Paths

Default paths use `/tmp/portal-data/` (⚠️ may be deleted on reboot).

**For production**, edit `docker-compose.yml` and change:
```yaml
volumes:
  - /tmp/portal-data/postgres → /var/lib/portal-data/postgres
  - /tmp/portal-data/uploads → /var/lib/portal-data/uploads
```

## Environment

Create `.env`:
```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://portal:portal@db:5432/portal_db
ALLOWED_ORIGINS=http://localhost:3000,http://localhost
```

## API Documentation

- Base: http://localhost:8000
- Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Extending

1. Add model in `app/db/models.py`
2. Create schema in `app/schemas/`
3. Create endpoint in `app/api/v1/endpoints/`
4. Register in `app/api/v1/router.py`

## Related

- **Frontend**: [portal-frontend](https://github.com/YOUR_USERNAME/portal-frontend)

## License

See LICENSE file.
