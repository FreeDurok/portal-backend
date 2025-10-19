# Portal Backend


https://github.com/user-attachments/assets/2fb68021-1909-4688-8b18-b022c944bd67


FastAPI backend with PostgreSQL, JWT authentication and OIDC support.

> **Note**: This backend works with [portal-frontend](https://github.com/freedurok/portal-frontend). Clone both repos in the same parent folder for full stack mode.

> ⚠️ **Disclaimer**: This application was created for fun and learning purposes. Bugs are guaranteed! Use at your own risk.

## Features

- 🚀 FastAPI with async support
- 🔐 JWT authentication
- 🗄️ PostgreSQL database
- 🐳 Docker with hot-reload
- 📝 Auto-generated API docs

## Quick Start

```bash
# Clone the repository
git clone https://github.com/freedurok/portal-backend.git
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

## First Admin User

A default admin user is **automatically created** on first startup:

```
Email:    admin@example.com
Username: admin
Password: admin123
```

**⚠️ IMPORTANT**: Change the password immediately after first login!

### Custom Admin Credentials

Set environment variables before starting:

```bash
export ADMIN_EMAIL="your-admin@example.com"
export ADMIN_USERNAME="youradmin"
export ADMIN_PASSWORD="YourSecurePassword123"

./start-dev.sh
```

Or add to `.env`:
```env
ADMIN_EMAIL=your-admin@example.com
ADMIN_USERNAME=youradmin
ADMIN_PASSWORD=YourSecurePassword123
```

The credentials will appear in the logs when the container starts.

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

- **Frontend**: [portal-frontend](https://github.com/freedurok/portal-frontend)

## License

See LICENSE file.
