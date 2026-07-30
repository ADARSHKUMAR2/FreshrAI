from pathlib import Path
from fastapi import UploadFile, HTTPException

# Upload path configuration
UPLOAD_PATH = Path("./uploads")
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB

# Create uploads directory if it doesn't exist
UPLOAD_PATH.mkdir(parents=True, exist_ok=True)

def validate_pdf_file(file: UploadFile) -> None:
    """Validates that uploaded file is a PDF"""
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

def validate_file_size(contents: bytes) -> None:
    """Validates file size is within limits"""
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE / (1024*1024)}MB"
        )
