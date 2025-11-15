from fastapi import APIRouter, File, UploadFile, HTTPException
import uuid
import os
from pathlib import Path
import pdfplumber

# Relative imports
from ..config import settings
from ..models.schemas import UploadResponse

router = APIRouter()

class TextExtractor:
    def extract_from_pdf(self, pdf_path: str) -> dict:
        full_text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                page_count = len(pdf.pages)
                for page in pdf.pages:
                    page_text = page.extract_text() or ""
                    full_text += page_text + "\n"
            return {"full_text": full_text.strip(), "page_count": page_count, "total_length": len(full_text)}
        except Exception as e:
            # Fallback for errors
            return {"full_text": "Extraction error: " + str(e), "page_count": 0, "total_length": 0}

@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload and process a PDF file (PDF Section 3.2, Listing 20)
    """
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    document_id = str(uuid.uuid4())
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / f"{document_id}.pdf"

    try:
        content = await file.read()
        with open(file_path, 'wb') as f:
            f.write(content)

        # Real extraction with pdfplumber (Step 5)
        extractor = TextExtractor()
        extraction = extractor.extract_from_pdf(str(file_path))
        page_count = extraction["page_count"]
        extracted_length = extraction["total_length"]

        # Save extracted text
        text_path = upload_dir / f"{document_id}_text.txt"
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write(extraction["full_text"])

        return UploadResponse(
            status="success",
            document_id=document_id,
            filename=file.filename,
            page_count=page_count,
            extracted_text_length=extracted_length,
            message="PDF processed successfully"
        )

    except Exception as e:
        if file_path.exists():
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
