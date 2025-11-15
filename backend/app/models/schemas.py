from pydantic import BaseModel
from typing import List, Optional

class UploadResponse(BaseModel):
    status: str
    document_id: str
    filename: str
    page_count: int
    extracted_text_length: int
    message: str

# Add later for extraction/chat (PDF Listing 23, page 31)
class ExtractCharactersRequest(BaseModel):
    document_id: str
    min_mentions: Optional[int] = 5
    max_characters: Optional[int] = 10

class Character(BaseModel):
    character_id: str
    name: str
    mention_count: int
    first_appearance: str
    description: str
    traits: List[str]
    relationships: List[str]

class ExtractCharactersResponse(BaseModel):
    status: str
    document_id: str
    characters: List[Character]
    total_characters_found: int

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    context_window: Optional[int] = 10
    temperature: Optional[float] = 0.7

class ChatResponse(BaseModel):
    status: str
    character_id: str
    response: str
    context_used: List[str]