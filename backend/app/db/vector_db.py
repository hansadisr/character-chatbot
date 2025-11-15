# app/db/vector_db.py
import faiss
import numpy as np
from app.services.embedding_service import EmbeddingService

embed_service = EmbeddingService()

def initialize_vector_db():
    dimension = 768  # Gemini embedding-001 size
    index = faiss.IndexFlatL2(dimension)
    faiss.write_index(index, "./data/vectors/index.faiss")

def store_embedding(collection_name: str, text: str, metadata: dict):
    vector = embed_service.generate_embedding(text)
    index = faiss.read_index("./data/vectors/index.faiss")
    index.add(np.array([vector]))
    faiss.write_index(index, "./data/vectors/index.faiss")
    # Store metadata separately (e.g., JSON file per collection)

def retrieve_relevant_chunks(collection_name: str, query: str, k: int = 5) -> list:
    query_emb = embed_service.generate_embedding(query)
    index = faiss.read_index("./data/vectors/index.faiss")
    distances, indices = index.search(np.array([query_emb]), k)
    # Return chunks based on indices (fetch from metadata store)
    return []  # Placeholder: implement chunk retrieval