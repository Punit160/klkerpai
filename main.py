"""FastAPI application entry point"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.routes import query, formatting, laravel
from config.settings import get_settings
from app.utils.logger import get_logger
import os

logger = get_logger(__name__)

# Get settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="AI microservice for Text-to-SQL conversion",
    debug=settings.debug
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "app", "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Include routers
app.include_router(query.router)
app.include_router(formatting.router)
app.include_router(laravel.router)


@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info(
        f"Application starting",
        extra={
            "app_name": settings.app_name,
            "version": settings.version,
            "environment": settings.environment
        }
    )
    
    # Open browser automatically
    import webbrowser
    import threading
    import time
    
    def open_browser():
        time.sleep(1)  # Wait for server to be ready
        webbrowser.open(f"http://localhost:{settings.port}")
    
    # Start browser opening in background thread
    thread = threading.Thread(target=open_browser, daemon=True)
    thread.start()


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info("Application shutting down")


@app.get("/")
async def root():
    """Root endpoint - serve the chatbot UI"""
    ui_path = os.path.join(os.path.dirname(__file__), "app", "static", "index.html")
    if os.path.exists(ui_path):
        return FileResponse(ui_path, media_type="text/html")
    return {
        "message": "KLK Chatbot API",
        "version": settings.version,
        "docs": "/docs",
        "ui": "/index.html"
    }


@app.get("/ui")
async def chatbot_ui():
    """Serve chatbot UI"""
    ui_path = os.path.join(os.path.dirname(__file__), "app", "static", "index.html")
    if os.path.exists(ui_path):
        return FileResponse(ui_path, media_type="text/html")
    return {"error": "UI not found"}


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
