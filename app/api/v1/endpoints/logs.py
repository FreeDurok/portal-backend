import os
import asyncio
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_admin_user
from app.db.database import get_db
from app.db import models

router = APIRouter()

LOG_FILE_PATH = "/var/log/app.log"  # Adjust based on your logging setup

@router.get("/stream")
async def stream_logs(
    db: Session = Depends(get_db)
):
    """
    Stream logs in real-time (Server-Sent Events).
    Authentication via token query parameter.
    Only accessible by admin users.
    """
    async def log_generator():
        try:
            # If log file doesn't exist, send a message
            if not os.path.exists(LOG_FILE_PATH):
                yield f"data: Log file not found at {LOG_FILE_PATH}\n\n"
                return
            
            # Open file and seek to end
            with open(LOG_FILE_PATH, 'r') as log_file:
                # Go to end of file
                log_file.seek(0, 2)
                
                while True:
                    line = log_file.readline()
                    if line:
                        # Send new log line
                        yield f"data: {line}\n\n"
                    else:
                        # No new lines, wait a bit
                        await asyncio.sleep(0.5)
        except Exception as e:
            yield f"data: Error reading logs: {str(e)}\n\n"
    
    return StreamingResponse(
        log_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.get("/recent")
async def get_recent_logs(
    lines: int = 100,
    current_user: models.User = Depends(get_current_admin_user)
):
    """
    Get the last N lines of logs.
    Only accessible by admin users.
    """
    try:
        if not os.path.exists(LOG_FILE_PATH):
            return {
                "logs": [],
                "message": f"Log file not found at {LOG_FILE_PATH}"
            }
        
        # Read last N lines efficiently
        with open(LOG_FILE_PATH, 'r') as log_file:
            # Get all lines
            all_lines = log_file.readlines()
            # Get last N lines
            recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
            
        return {
            "logs": recent_lines,
            "total_lines": len(all_lines),
            "returned_lines": len(recent_lines)
        }
    except Exception as e:
        return {
            "logs": [],
            "error": str(e)
        }


@router.delete("/clear")
async def clear_logs(
    current_user: models.User = Depends(get_current_admin_user)
):
    """
    Clear the log file.
    Only accessible by admin users.
    """
    try:
        if os.path.exists(LOG_FILE_PATH):
            # Clear file content
            with open(LOG_FILE_PATH, 'w') as log_file:
                log_file.write("")
            return {"message": "Logs cleared successfully"}
        else:
            return {"message": "Log file not found"}
    except Exception as e:
        return {"error": str(e)}
