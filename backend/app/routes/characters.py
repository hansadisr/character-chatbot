from fastapi import APIRouter, HTTPException
from pathlib import Path

# Relative imports
from ..config import settings
from ..models.schemas import ExtractCharactersRequest, ExtractCharactersResponse, Character
from ..services.character_service import CharacterService

router = APIRouter()
character_service = CharacterService()

@router.post("/extract_characters", response_model=ExtractCharactersResponse)
async def extract_characters(request: ExtractCharactersRequest):
    """
    Extract characters from uploaded document (PDF Section 3.3, Listing 21)
    """
    upload_dir = Path(settings.upload_dir)
    text_path = upload_dir / f"{request.document_id}_text.txt"
    try:
        with open(text_path, 'r', encoding='utf-8') as f:
            full_text = f.read()
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Document {request.document_id} not found - upload a PDF first")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading text: {str(e)}")

    characters = character_service.extract_characters(
        text=full_text,
        min_mentions=request.min_mentions or settings.min_character_mentions
    )
    if request.max_characters:
        characters = characters[:request.max_characters]

    return ExtractCharactersResponse(
        status="success",
        document_id=request.document_id,
        characters=characters,
        total_characters_found=len(characters)
    )