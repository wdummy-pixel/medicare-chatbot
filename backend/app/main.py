"""
FastAPI Main Application
Multi-tenant Healthcare Chatbot with JWT Authentication
"""
import os
import logging
from contextlib import asynccontextmanager
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import analytics
from app.core.config import settings
from app.core.logging import setup_logging
from app.api.routes import auth, chat, patients, appointments, doctors, health
from app.api.routes import widget
from app.services.session_cleanup_service import cleanup_service
import asyncio

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan"""
    logger.info("=" * 70)
    logger.info("🏥 Medicare Chatbot Widget API Starting")
    logger.info("=" * 70)
    logger.info(f"📦 Version: {settings.VERSION}")
    logger.info(f"🗄️  Database: {settings.DB_NAME}")
    logger.info(f"🔐 JWT Auth: Enabled")
    logger.info(f"🤖 Azure OpenAI: {settings.AZURE_OPENAI_DEPLOYMENT_NAME}")
    logger.info(f"🔧 FastMCP: In-Process Mode")
    logger.info(f"⏱️  Session Timeout: {settings.SESSION_TIMEOUT_MINUTES} minutes")
    logger.info("=" * 70)
    
    yield
    
    logger.info("🛑 Application shutting down...")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler for startup and shutdown
    Replaces deprecated @app.on_event
    """
    logger.info("🚀 Starting Medicare Chatbot API...")
    
    cleanup_task = asyncio.create_task(cleanup_service.start())
    logger.info("✓ Session cleanup service started")
    
    yield 
    
    logger.info("🛑 Shutting down Medicare Chatbot API...")
    cleanup_service.stop()
    cleanup_task.cancel()
    try:
        await cleanup_task
    except asyncio.CancelledError:
        logger.info("✓ Cleanup task cancelled")
    
    logger.info("✓ Shutdown complete")

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="Healthcare Chatbot Widget integrated with Medicare Dashboard",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/patient", tags=["Authentication"])
app.include_router(chat.router, tags=["Chat"])
app.include_router(patients.router, prefix="/api/patients", tags=["Patients"])
app.include_router(appointments.router, prefix="/api/appointments", tags=["Appointments"])
app.include_router(doctors.router, prefix="/api/doctors", tags=["Doctors"])
app.include_router(health.router, tags=["Health"])
app.include_router(widget.router, prefix="/api/widget", tags=["widget"])
app.include_router(analytics.router)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.VERSION,
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }



if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT"))
    host = os.getenv("HOST")
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=settings.DEBUG,
        log_level="info"
    )
