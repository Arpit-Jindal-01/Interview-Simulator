"""
FastAPI main application entry point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.routers import interview
from app.services.embeddings import get_embedding_service

# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    # Startup: Initialize embedding model
    print("🚀 Starting Interview Simulator API...")
    print("📦 Loading embedding model...")
    
    try:
        embedding_service = get_embedding_service()
        print("✅ Embedding model loaded successfully")
    except Exception as e:
        print(f"❌ Error loading embedding model: {e}")
        raise
    
    print("✅ API is ready to accept requests")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down Interview Simulator API...")


# Create FastAPI app
app = FastAPI(
    title="AI Interview Simulator",
    description="Intelligent interview simulation with scoring and feedback",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(interview.router)


@app.get("/")
async def root():
    """
    Root endpoint
    """
    return {
        "message": "Welcome to AI Interview Simulator API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "service": "Interview Simulator"
    }


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )
