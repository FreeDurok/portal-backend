from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db import models
from app.schemas.application import Application

router = APIRouter()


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
