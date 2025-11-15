from fastapi import APIRouter, HTTPException
from typing import Optional

# Relative imports
from ..models.schemas import ChatRequest, ChatResponse
from ..services.chat_service import ChatService

router = APIRouter()
chat_service = ChatService()

@router.post("/chat/{character_id}", response_model=ChatResponse)
async def chat_with_character(character_id: str, request: ChatRequest):
    """
    Chat with a character (PDF Section 3.4, Listing 22)
    """
    if not character_id:
        raise HTTPException(status_code=400, detail="Character ID required")

    response = chat_service.generate_response(
        character_id=character_id,
        message=request.message,
        session_id=request.session_id,
        context_window=request.context_window,
        temperature=request.temperature
    )

    return ChatResponse(
        status="success",
        character_id=character_id,
        response=response["reply"],
        context_used=response["retrieved_chunks"]
    )