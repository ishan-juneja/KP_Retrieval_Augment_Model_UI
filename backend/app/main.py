"""
Main FastAPI application for KP RAG Dashboard Backend
Provides pipeline API layer over existing RAG functionality
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import os
import sys
from contextlib import asynccontextmanager

# Add project root to Python path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from app.core.config import settings
from app.core.database import engine, create_tables
from app.api.v1 import chat, analysis, batch, articles, diagnostics

# Import pipeline modules to ensure they're available
from app.api.pipelines.rag_pipeline import RAGPipeline


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager
    Handles startup and shutdown events
    """
    # Startup
    print("🚀 Starting KP RAG Dashboard Backend...")
    
    # Create database tables if they don't exist
    try:
        await create_tables()
        print("✅ Database tables initialized")
    except Exception as e:
        print(f"⚠️ Database initialization warning: {e}")
    
    # Test RAG pipeline connectivity
    try:
        # Use the global pipeline instance for the connectivity test so the
        # instance methods are bound correctly. Import inside the block to avoid
        # circular import issues.
        from app.api.pipelines.rag_pipeline import rag_pipeline
        test_result = await rag_pipeline.test_connectivity()
        if test_result['success']:
            print("✅ RAG pipeline connectivity verified")
        else:
            print(f"⚠️ RAG pipeline warning: {test_result['message']}")
    except Exception as e:
        print(f"⚠️ RAG pipeline test failed: {e}")
    
    print("✅ Backend startup complete")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down KP RAG Dashboard Backend...")
    print("✅ Backend shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="KP RAG Dashboard API",
    description="Backend API for Kaiser Permanente RAG Dashboard - Pipeline layer over existing RAG functionality",
    version="1.0.0",
    docs_url="/docs" if settings.environment == "development" else None,
    redoc_url="/redoc" if settings.environment == "development" else None,
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    # allow_origins=settings.allowed_origins,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request, call_next):
    """Add security headers to all responses"""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler for unhandled errors"""
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Internal server error",
            "message": str(exc) if settings.environment == "development" else "An unexpected error occurred"
        }
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint for deployment monitoring"""
    return {
        "status": "healthy",
        "service": "KP RAG Dashboard Backend",
        "version": "1.0.0",
        "environment": settings.environment
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with basic API information"""
    return {
        "message": "KP RAG Dashboard Backend API",
        "version": "1.0.0",
        "docs_url": "/docs" if settings.environment == "development" else None,
        "health_check": "/health"
    }


# Mount API routers
app.include_router(
    chat.router,
    prefix="/api/v1/chat",
    tags=["Chat & RAG"]
)

app.include_router(
    analysis.router,
    prefix="/api/v1/analysis",
    tags=["Query Analysis"]
)

app.include_router(
    batch.router,
    prefix="/api/v1/batch",
    tags=["Batch Processing"]
)

app.include_router(
    articles.router,
    prefix="/api/v1/articles",
    tags=["Article Management"]
)

app.include_router(
    diagnostics.router,
    prefix="/api/v1/diagnostics",
    tags=["Article Diagnostics"]
)


if __name__ == "__main__":
    # For development only - use gunicorn in production
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if settings.environment == "development" else False,
        log_level="info"
    ) 