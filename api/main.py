"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from api.health import router as health_router
from api.middleware import (
    ErrorHandlerMiddleware,
    LoggingMiddleware,
    RequestIDMiddleware,
)
from api.websocket_handler import router as websocket_router
from config import get_settings, setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    settings = get_settings()
    
    # Startup
    setup_logging(level=settings.log_level)
    logger.info("Voice Agent API starting...")
    logger.info(f"Supported languages: {settings.supported_languages}")
    
    yield
    
    # Shutdown
    logger.info("Voice Agent API shutting down...")


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    settings = get_settings()
    
    app = FastAPI(
        title="Voice Agent API",
        description="Real-time multilingual voice agent with Hindi/English support",
        version="0.1.0",
        lifespan=lifespan,
    )
    
    # Middleware (order matters - first added = outermost)
    app.add_middleware(ErrorHandlerMiddleware)
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(RequestIDMiddleware)
    
    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.server.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Routers
    app.include_router(health_router)
    app.include_router(websocket_router)
    
    @app.get("/")
    async def root():
        """Root endpoint."""
        return {
            "name": "Voice Agent API",
            "version": "0.1.0",
            "docs": "/docs",
            "health": "/health",
        }
    
    return app


# Create app instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    uvicorn.run(
        "api.main:app",
        host=settings.server.host,
        port=settings.server.port,
        reload=settings.server.debug,
    )
