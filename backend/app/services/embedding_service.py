# app/services/embedding_service.py
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.config import settings
import numpy as np

class EmbeddingService:
    def __init__(self):
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",  # Free Gemini embedding model
            google_api_key=settings.gemini_api_key
        )

    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text (e.g., character context)"""
        return self.embeddings.embed_query(text)

    def create_character_embeddings(self, character_id: str, name: str, full_text: str) -> dict:
        """Create and store character-specific embeddings"""
        # Chunk text relevant to character (e.g., filter mentions)
        relevant_chunks = self._extract_relevant_chunks(full_text, name)
        embeddings = [self.generate_embedding(chunk) for chunk in relevant_chunks]
        
        # Store in vector DB (e.g., FAISS)
        from app.db.vector_db import store_embedding
        collection_name = f"{character_id}_embeddings"
        for i, emb in enumerate(embeddings):
            store_embedding(collection_name, emb, {"chunk_id": i, "text": relevant_chunks[i]})
        
        return {"collection_name": collection_name, "num_chunks": len(relevant_chunks)}

    def _extract_relevant_chunks(self, text: str, name: str, chunk_size: int = 500) -> list:
        # Simple chunking: split text, filter chunks mentioning the character
        words = text.split()
        chunks = [' '.join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
        return [chunk for chunk in chunks if name.lower() in chunk.lower()]