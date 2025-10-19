from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ServiceStatus(BaseModel):
    """Service status response schema"""
    name: str
    status: str  # "healthy", "degraded", "down"
    response_time: float  # in milliseconds
    message: Optional[str] = None
    last_check: datetime


class ApplicationHealthStatus(BaseModel):
    """Application health status"""
    id: int
    name: str
    url: str
    icon_file: Optional[str] = None
    status: str  # "healthy", "degraded", "down", "unreachable"
    status_code: Optional[int] = None
    response_time: float  # in milliseconds
    message: Optional[str] = None
    last_check: datetime


class HealthCheckResponse(BaseModel):
    """Complete health check response"""
    overall_status: str  # "healthy", "degraded", "down"
    timestamp: datetime
    services: dict[str, ServiceStatus]
    applications: List[ApplicationHealthStatus]
    uptime: float  # in seconds
