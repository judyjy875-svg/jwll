"""
Jewelry E-Commerce and AI Design Platform - FastAPI Backend
Main Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routers
from routers import auth, ecommerce, admin, ai_design
from database import create_tables

# Create FastAPI application
app = FastAPI(
    title="Jewelry E-Commerce API",
    description="Backend API for Jewelry E-commerce and AI Design Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration - Allow all origins for frontend compatibility
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for HTML/JS frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(auth.router)
app.include_router(ecommerce.router)
app.include_router(admin.router)
app.include_router(ai_design.router)

# Root endpoint
@app.get("/")
def read_root():
    return {
        "message": "Welcome to Jewelry E-Commerce API",
        "version": "1.0.0",
        "documentation": "/docs",
        "endpoints": {
            "auth": "/api/auth",
            "ecommerce": "/api/ecommerce",
            "admin": "/api/admin",
            "ai_design": "/api/ai"
        }
    }

# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "jewelry-api",
        "timestamp": __import__('datetime').datetime.utcnow().isoformat()
    }

# Startup event to create database tables
@app.on_event("startup")
def startup_event():
    print("Creating database tables...")
    create_tables()
    print("Database tables created successfully!")

# Error handlers
@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)}
    )

if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    reload = os.getenv("DEBUG", "true").lower() == "true"
    
    print(f"Starting server at http://{host}:{port}")
    print(f"API Documentation: http://{host}:{port}/docs")
    
    uvicorn.run("main:app", host=host, port=port, reload=reload)
