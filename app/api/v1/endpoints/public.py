from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import datetime
import time
import httpx
from app.db.database import get_db
from app.db import models
from app.schemas.application import Application
from app.schemas.monitoring import HealthCheckResponse, ServiceStatus

router = APIRouter()

# Track server start time for uptime calculation
server_start_time = time.time()

# HTTP client configuration
HTTP_TIMEOUT = 2.0  # seconds - reduced for faster UI response


@router.get("/applications", response_model=List[Application])
def get_public_applications(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get all ACTIVE applications (public endpoint).
    Only returns applications where is_active=True for public portal view.
    """
    applications = db.query(models.Application).filter(
        models.Application.is_active == True
    ).order_by(models.Application.order).offset(skip).limit(limit).all()
    
    return applications


@router.get("/applications/{application_id}", response_model=Application)
def get_public_application(
    application_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific ACTIVE application by ID (public endpoint).
    Only returns the application if it's active.
    """
    application = db.query(models.Application).filter(
        models.Application.id == application_id,
        models.Application.is_active == True
    ).first()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found or not active"
        )
    
    return application


@router.get("/health", response_model=HealthCheckResponse)
async def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint - monitors all services status
    Public endpoint for monitoring system health
    """
    services = {}
    overall_status = "healthy"
    
    # Check Database
    db_start = time.time()
    try:
        db.execute(text("SELECT 1"))
        db_response_time = (time.time() - db_start) * 1000
        services["database"] = ServiceStatus(
            name="Database",
            status="healthy" if db_response_time < 100 else "degraded",
            response_time=round(db_response_time, 2),
            message=f"Response time: {round(db_response_time, 2)}ms",
            last_check=datetime.now()
        )
        if db_response_time >= 100:
            overall_status = "degraded"
    except Exception as e:
        services["database"] = ServiceStatus(
            name="Database",
            status="down",
            response_time=0,
            message=f"Connection failed: {str(e)}",
            last_check=datetime.now()
        )
        overall_status = "down"
    
    # Check API Service
    api_start = time.time()
    try:
        # Simple internal check
        api_response_time = (time.time() - api_start) * 1000
        services["api"] = ServiceStatus(
            name="API Service",
            status="healthy",
            response_time=round(api_response_time, 2),
            message="API is operational",
            last_check=datetime.now()
        )
    except Exception as e:
        services["api"] = ServiceStatus(
            name="API Service",
            status="down",
            response_time=0,
            message=f"Service error: {str(e)}",
            last_check=datetime.now()
        )
        overall_status = "down"
    
    # Check Applications Count
    apps_start = time.time()
    try:
        total_apps = db.query(models.Application).count()
        active_apps = db.query(models.Application).filter(
            models.Application.is_active == True
        ).count()
        apps_response_time = (time.time() - apps_start) * 1000
        services["applications"] = ServiceStatus(
            name="Applications",
            status="healthy",
            response_time=round(apps_response_time, 2),
            message=f"{active_apps}/{total_apps} apps active",
            last_check=datetime.now()
        )
    except Exception as e:
        services["applications"] = ServiceStatus(
            name="Applications",
            status="down",
            response_time=0,
            message=f"Failed to fetch: {str(e)}",
            last_check=datetime.now()
        )
        if overall_status != "down":
            overall_status = "degraded"
    
    # Check Applications Health
    applications_health = []
    try:
        apps = db.query(models.Application).filter(
            models.Application.is_active == True
        ).all()
        
        async def check_app_health(app):
            """Check health of a single application"""
            app_start = time.time()
            status_info = {
                "id": app.id,
                "name": app.name,
                "url": app.url,
                "icon_file": app.icon_file,
                "last_check": datetime.now()
            }
            
            try:
                async with httpx.AsyncClient(timeout=HTTP_TIMEOUT) as client:
                    response = await client.get(app.url, follow_redirects=True)
                    response_time = (time.time() - app_start) * 1000
                    
                    status_info["response_time"] = round(response_time, 2)
                    status_info["status_code"] = response.status_code
                    
                    if response.status_code == 200:
                        if response_time < 1000:
                            status_info["status"] = "healthy"
                            status_info["message"] = f"HTTP {response.status_code} - OK"
                        else:
                            status_info["status"] = "degraded"
                            status_info["message"] = f"HTTP {response.status_code} - Slow response"
                    elif 200 <= response.status_code < 400:
                        status_info["status"] = "healthy"
                        status_info["message"] = f"HTTP {response.status_code}"
                    else:
                        status_info["status"] = "down"
                        status_info["message"] = f"HTTP {response.status_code}"
                        
            except httpx.TimeoutException:
                status_info["status"] = "down"
                status_info["status_code"] = None
                status_info["response_time"] = HTTP_TIMEOUT * 1000
                status_info["message"] = "Timeout - Application not responding"
            except Exception as e:
                status_info["status"] = "unreachable"
                status_info["status_code"] = None
                status_info["response_time"] = 0
                status_info["message"] = f"Unreachable: {str(e)[:100]}"
            
            return status_info
        
        # Check all apps concurrently
        import asyncio
        applications_health = await asyncio.gather(
            *[check_app_health(app) for app in apps]
        )
        
        # Update overall status based on application health
        down_apps = sum(1 for app in applications_health if app["status"] in ["down", "unreachable"])
        if down_apps > 0:
            overall_status = "degraded" if overall_status == "healthy" else overall_status
            
    except Exception as e:
        print(f"Error checking applications health: {e}")
        # Continue without application health data
    
    # Calculate uptime
    uptime = time.time() - server_start_time
    
    return HealthCheckResponse(
        overall_status=overall_status,
        timestamp=datetime.now(),
        services=services,
        applications=applications_health,
        uptime=round(uptime, 2)
    )
