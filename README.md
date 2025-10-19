# Portal Backend

FastAPI backend per il portale applicazioni con autenticazione JWT, database e supporto OIDC.

## 🚀 Quick Start

### Con Docker (Raccomandato)

```bash
# Build
./build.sh

# Start
./start.sh

# Stop
./stop.sh
```

### Senza Docker

```bash
# Setup
./setup.sh

# Start development
./dev.sh
```

## 📦 Docker

Il progetto include configurazione Docker completa:

- **Dockerfile** - Immagine ottimizzata multi-stage
- **docker-compose.yml** - Setup completo con PostgreSQL
- Script bash per gestione semplificata

### Variabili d'Ambiente

Copia `.env.example` in `.env` e configura:

```env
DATABASE_URL=postgresql://portal:portal@db:5432/portal_db
SECRET_KEY=your-secret-key-here
ALLOWED_ORIGINS=http://localhost:3000
```

## Caratteristiche

- **FastAPI** - Framework moderno e veloce
- **SQLAlchemy** - ORM per database
- **PostgreSQL/SQLite** - Supporto database multipli
- **JWT Authentication** - Autenticazione con token
- **OIDC Support** - Integrazione OpenID Connect (configurabile)
- **Architettura modulare** - Facilmente estendibile
- **Docker ready** - Completamente containerizzato

## Struttura

```
portal-backend/
├── app/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── endpoints/
│   │   │   │   ├── auth.py         # Autenticazione
│   │   │   │   ├── applications.py # Gestione applicazioni
│   │   │   │   └── users.py        # Gestione utenti
│   │   │   └── router.py
│   │   └── dependencies.py
│   ├── core/
│   │   ├── config.py               # Configurazione
│   │   └── security.py             # Sicurezza e JWT
│   ├── db/
│   │   ├── database.py             # Database setup
│   │   └── models.py               # Modelli SQLAlchemy
│   ├── schemas/
│   │   ├── application.py          # Pydantic schemas
│   │   └── user.py
│   └── main.py                     # Entry point
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── build.sh                        # Build Docker image
├── start.sh                        # Start con Docker
├── stop.sh                         # Stop containers
├── setup.sh                        # Setup locale
└── dev.sh                          # Start dev locale
```

## 🔧 Sviluppo Locale

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

L'API sarà disponibile su: http://localhost:8000

## API Endpoints

### Pubblici
- `GET /` - Info API
- `GET /health` - Health check
- `GET /api/v1/applications` - Lista applicazioni attive
- `POST /api/v1/auth/register` - Registrazione
- `POST /api/v1/auth/login` - Login

### Protetti (Admin)
- `POST /api/v1/applications` - Crea applicazione
- `PUT /api/v1/applications/{id}` - Modifica applicazione
- `DELETE /api/v1/applications/{id}` - Elimina applicazione
- `GET /api/v1/users` - Lista utenti
- `PUT /api/v1/users/{id}` - Modifica utente

## Documentazione API

Una volta avviato il server, la documentazione interattiva è disponibile su:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Database

Di default usa SQLite per sviluppo. Per produzione, configura PostgreSQL nel file `.env`:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/portal_db
```

## Estensione Moduli

Per aggiungere nuovi moduli:

1. Crea nuovo modello in `app/db/models.py`
2. Crea schema in `app/schemas/`
3. Crea endpoint in `app/api/v1/endpoints/`
4. Registra router in `app/api/v1/router.py`

## OIDC Integration

Per abilitare OIDC, configura nel `.env`:

```env
OIDC_ENABLED=true
OIDC_DISCOVERY_URL=https://your-provider.com/.well-known/openid-configuration
OIDC_CLIENT_ID=your-client-id
OIDC_CLIENT_SECRET=your-client-secret
OIDC_REDIRECT_URI=http://localhost:8000/api/v1/auth/oidc/callback
```

## Primo Admin

Il primo utente registrato deve essere promosso manualmente a admin nel database:

```sql
UPDATE users SET is_admin = true WHERE id = 1;
```

## Sicurezza

- Cambia `SECRET_KEY` in produzione
- Usa HTTPS in produzione
- Configura CORS appropriatamente
- Usa password sicure per database
