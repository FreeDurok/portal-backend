import logging
from logging.handlers import RotatingFileHandler
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.router import api_router
from app.db.database import engine
from app.db import models
from app.core.init_db import init_db

# Configure logging with rotation
# Max 10MB per file, keep 5 backup files = max 50MB total
file_handler = RotatingFileHandler(
    '/var/log/app.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5  # Keep 5 backup files (app.log.1, app.log.2, etc.)
)
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))

logging.basicConfig(
    level=logging.INFO,
    handlers=[file_handler, console_handler]
)

logger = logging.getLogger(__name__)

# Create database tables and initialize default admin
models.Base.metadata.create_all(bind=engine)
logger.info("Database tables created")

# Initialize database with default admin user
init_db()

app = FastAPI(
    title=settings.APP_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging middleware
# Security note: /register endpoint is disabled - only admins can create users via /users endpoint
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # Skip logging for /logs read endpoints to prevent log saturation
    skip_log_paths = ['/logs/recent', '/logs/stream']
    if any(path in request.url.path for path in skip_log_paths):
        return await call_next(request)
    
    # Log incoming request (without body to avoid consuming the stream)
    log_msg = f"🔵 {request.method} {request.url.path} - Client: {request.client.host if request.client else 'unknown'}"
    logger.info(log_msg)
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration = time.time() - start_time
    
    # Log response with status and duration
    status_emoji = "✅" if response.status_code < 400 else "❌"
    logger.info(f"{status_emoji} {request.method} {request.url.path} - Status: {response.status_code} - Duration: {duration:.3f}s")
    
    return response

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {"message": "Application Portal API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
