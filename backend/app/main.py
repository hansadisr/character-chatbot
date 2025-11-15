from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

# Relative import for package-local config
try:
    from .config import settings
except ImportError as e:
    logging.warning(f"Config import failed: {e}. Using fallback.")
    # Fallback settings
    class Settings:
        app_name = "Character Chatbot API"
        version = "1.0.0"
    settings = Settings()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="Multi-Character Conversational Chatbot System"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Relative import for upload
try:
    from .routes import upload
    app.include_router(upload.router, prefix="/api/v1", tags=["Upload"])
    logging.info("Upload router included successfully")
except ImportError as e:
    logging.warning(f"Upload import failed: {e}; skipping.")

# Relative import for characters
try:
    from .routes import characters
    app.include_router(characters.router, prefix="/api/v1", tags=["Characters"])
    logging.info("Characters router included successfully")
except ImportError as e:
    logging.warning(f"Characters import failed: {e}; skipping.")

# Relative import for chat
try:
    from .routes import chat
    app.include_router(chat.router, prefix="/api/v1", tags=["Chat"])
    logging.info("Chat router included successfully")
except ImportError as e:
    logging.warning(f"Chat import failed: {e}; skipping.")

@app.get("/")
async def root():
    return {"message": "Character Chatbot API", "version": settings.version, "docs": "/docs"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

logger.info("FastAPI app created successfully")