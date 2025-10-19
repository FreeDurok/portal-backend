from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os
import uuid
import shutil
from pathlib import Path
from app.db.database import get_db
from app.db import models
from app.schemas.application import Application, ApplicationCreate, ApplicationUpdate
from app.api.dependencies import get_current_admin_user

router = APIRouter()

# Directory per salvare le icone caricate
UPLOAD_DIR = Path("/app/uploads/icons")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Formati consentiti
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif", ".ico"}


# ============================================================================
# ADMIN ENDPOINTS - Require authentication and admin permissions
# ============================================================================

@router.get("/", response_model=List[Application])
def get_all_applications(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """
    Get ALL applications (admin only).
    Returns both active and inactive applications for management.
    """
    applications = db.query(models.Application).order_by(
        models.Application.order
    ).offset(skip).limit(limit).all()
    
    return applications


# IMPORTANT: Icon endpoint must be BEFORE /{application_id} to avoid routing conflicts
@router.get("/icons/{filename}")
async def get_icon(filename: str):
    """Serve uploaded icon files (public endpoint)."""
    file_path = UPLOAD_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Icon not found"
        )
    
    return FileResponse(file_path)


@router.get("/{application_id}", response_model=Application)
def get_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """
    Get a specific application by ID (admin only).
    """
    application = db.query(models.Application).filter(
        models.Application.id == application_id
    ).first()
    
    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    return application


@router.post("/", response_model=Application)
def create_application(
    application: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """Create a new application (admin only)."""
    # Convert empty strings to None for optional fields
    app_data = application.model_dump()
    if app_data.get('icon_url') == '':
        app_data['icon_url'] = None
    if app_data.get('icon_file') == '':
        app_data['icon_file'] = None
    if app_data.get('description') == '':
        app_data['description'] = None
    if app_data.get('category') == '':
        app_data['category'] = None
    
    db_application = models.Application(**app_data)
    db.add(db_application)
    db.commit()
    db.refresh(db_application)
    
    return db_application


@router.put("/{application_id}", response_model=Application)
def update_application(
    application_id: int,
    application_update: ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """Update an application (admin only)."""
    db_application = db.query(models.Application).filter(
        models.Application.id == application_id
    ).first()
    
    if not db_application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    update_data = application_update.model_dump(exclude_unset=True)
    # Convert empty strings to None for optional fields
    for key in ['icon_url', 'icon_file', 'description', 'category']:
        if key in update_data and update_data[key] == '':
            update_data[key] = None
    
    for field, value in update_data.items():
        setattr(db_application, field, value)
    
    db.commit()
    db.refresh(db_application)
    
    return db_application


@router.delete("/{application_id}")
def delete_application(
    application_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_admin_user)
):
    """Delete an application (admin only)."""
    db_application = db.query(models.Application).filter(
        models.Application.id == application_id
    ).first()
    
    if not db_application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found"
        )
    
    # Delete icon file if exists
    if db_application.icon_file:
        icon_path = UPLOAD_DIR / db_application.icon_file
        if icon_path.exists():
            icon_path.unlink()
    
    db.delete(db_application)
    db.commit()
    
    return {"message": "Application deleted successfully"}


@router.post("/upload-icon", response_model=dict)
async def upload_icon(
    file: UploadFile = File(...),
    current_user: models.User = Depends(get_current_admin_user)
):
    """Upload an icon file (admin only)."""
    # Check file extension
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    
    # Generate unique filename
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = UPLOAD_DIR / unique_filename
    
    # Save file
    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )
    finally:
        file.file.close()
    
    return {
        "filename": unique_filename,
        "url": f"/api/v1/applications/icons/{unique_filename}"
    }
