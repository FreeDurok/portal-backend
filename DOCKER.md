# Portal Backend - Docker Compose Guide

Questo repository contiene i file Docker Compose per eseguire il backend sia standalone che insieme al frontend.

> **Nota**: Questo backend è progettato per lavorare con il [portal-frontend](https://github.com/YOUR_USERNAME/portal-frontend). 
> I file docker-compose in questo repository possono avviare entrambi i servizi se il repository frontend è posizionato in `../portal-frontend`.

## Profili Disponibili

- `backend`: Esegue solo DB + Backend
- `full`: Esegue DB + Backend + Frontend (richiede che il frontend sia clonato in `../portal-frontend`)

## Setup Completo per Full Stack

Se vuoi eseguire l'intera applicazione da questo repository:

```bash
# Clona entrambi i repository nella stessa cartella parent
cd /path/to/projects
git clone https://github.com/YOUR_USERNAME/portal-backend.git
git clone https://github.com/YOUR_USERNAME/portal-frontend.git

# Ora puoi usare il profilo full dal backend
cd portal-backend
docker compose -f docker-compose.dev.yml --profile full up
```

## Comandi di Avvio

### Development Mode

**Solo Backend (con DB):**
```bash
docker compose -f docker-compose.dev.yml --profile backend up
# oppure
./start-dev.sh
```

**Full Stack (Backend + Frontend):**
```bash
# Assicurati che portal-frontend sia in ../portal-frontend
docker compose -f docker-compose.dev.yml --profile full up
```

### Production Mode

**Solo Backend (con DB):**
```bash
docker compose --profile backend up -d
```

**Full Stack (Backend + Frontend):**
```bash
# Assicurati che portal-frontend sia in ../portal-frontend
docker compose --profile full up -d
```

## Comandi Utili

**Stop dei servizi:**
```bash
docker compose -f docker-compose.dev.yml --profile backend down
```

**Rebuild delle immagini:**
```bash
docker compose -f docker-compose.dev.yml --profile backend up --build
```

**Vedere i logs:**
```bash
docker compose -f docker-compose.dev.yml logs -f backend
```

**Pulire tutto (inclusi volumi):**
```bash
docker compose -f docker-compose.dev.yml --profile backend down -v
```

## Variabili d'Ambiente

Crea un file `.env` nella root del progetto:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql://portal:portal@db:5432/portal_db
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
```

## Architettura

- **Database**: PostgreSQL 17 con volume persistente
- **Backend**: FastAPI con hot-reload in development
- **Uploads**: Salvati in volume Docker condiviso
- **Network**: Tutti i servizi comunicano tramite `portal-network`

## Repository Collegati

- **Frontend**: [portal-frontend](https://github.com/YOUR_USERNAME/portal-frontend)
- **Deployment**: Per deployment completo, usa i docker-compose nella cartella parent che contiene entrambi i repository

## Note

- Il database usa un volume Docker persistente (`portal-postgres-data`)
- Gli uploads sono salvati in un volume Docker (`portal-uploads`) condiviso con il frontend quando in modalità full
- In modalità development, il codice è montato con hot-reload
- Per eseguire il full stack, il frontend deve essere clonato in `../portal-frontend` rispetto a questo repository
