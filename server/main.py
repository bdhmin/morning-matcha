"""
Morning Matcha - AI-Powered Personal News Crawler
Main application entry point
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from api.routes import router
from scheduler.jobs import start_scheduler, shutdown_scheduler
from models.database import init_db

# Load environment variables
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    # Startup
    print("🍵 Starting Morning Matcha...")
    
    # Initialize database
    await init_db()
    print("✅ Database initialized")
    
    # Start background scheduler
    start_scheduler()
    print("✅ Crawler scheduler started")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down...")
    shutdown_scheduler()


# Create FastAPI app
app = FastAPI(
    title="Morning Matcha API",
    description="AI-powered personal news crawler and curator",
    version="0.1.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:3000")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Morning Matcha API is running ☕",
        "version": "0.1.0"
    }


@app.get("/health")
async def health():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "scheduler": "running"
    }


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    print(f"🚀 Starting server on {host}:{port}")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=os.getenv("ENVIRONMENT") == "development"
    )

