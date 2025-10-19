from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime


class ApplicationBase(BaseModel):
    name: str
    description: Optional[str] = None
    url: str
    icon_url: Optional[str] = None
    icon_file: Optional[str] = None
    category: Optional[str] = None
    order: int = 0


class ApplicationCreate(ApplicationBase):
    is_active: Optional[bool] = True


class ApplicationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    url: Optional[str] = None
    icon_url: Optional[str] = None
    icon_file: Optional[str] = None
    is_active: Optional[bool] = None
    category: Optional[str] = None
    order: Optional[int] = None


class Application(ApplicationBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
