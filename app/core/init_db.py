"""Database initialization script - creates default admin user."""
import os
from sqlalchemy.orm import Session
from app.db.database import SessionLocal, engine
from app.db.models import Base, User
from app.core.security import get_password_hash


def init_db() -> None:
    """Initialize database with default admin user if needed."""
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if any admin user exists
        admin_exists = db.query(User).filter(User.is_admin == True).first()
        
        if not admin_exists:
            # Get credentials from environment or use defaults
            admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com")
            admin_username = os.getenv("ADMIN_USERNAME", "admin")
            admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
            
            # Create default admin user
            admin_user = User(
                email=admin_email,
                username=admin_username,
                hashed_password=get_password_hash(admin_password),
                is_admin=True,
                is_active=True
            )
            
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
            
            print("=" * 60)
            print("🔐 DEFAULT ADMIN USER CREATED")
            print("=" * 60)
            print(f"Email:    {admin_email}")
            print(f"Username: {admin_username}")
            print(f"Password: {admin_password}")
            print("=" * 60)
            print("⚠️  IMPORTANT: Change this password immediately!")
            print("=" * 60)
        else:
            print("✅ Admin user already exists - skipping creation")
            
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        db.rollback()
    finally:
        db.close()
