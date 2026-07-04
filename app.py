from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
import sys

try:
    import uvicorn
    HAS_UVICORN = True
except ImportError:
    HAS_UVICORN = False
    print("⚠️ uvicorn not installed. Run: pip install uvicorn")

from database import engine, Base, init_db
from routes import router

# Initialize database
init_db()

# Create tables
try:
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created/verified")
except Exception as e:
    print(f"❌ Error creating tables: {e}")
    sys.exit(1)

# Initialize app
app = FastAPI(
    title="MindGuard - AI Wellness Assistant",
    description="Your AI-powered wellness companion for mental health",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create necessary directories
os.makedirs("static/css", exist_ok=True)
os.makedirs("static/js", exist_ok=True)
os.makedirs("templates", exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routes
app.include_router(router)

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "MindGuard is running!",
        "version": "1.0.0",
        "environment": os.getenv("ENVIRONMENT", "development")
    }

if __name__ == "__main__":
    if HAS_UVICORN:
        port = int(os.getenv("PORT", 8000))
        # The server always BINDS to 0.0.0.0 so it's reachable from outside
        # the container (required by Render, Docker, etc). 0.0.0.0 is not
        # itself a valid address to type into a browser — it just means
        # "listen on every network interface this machine has."
        host = os.getenv("HOST", "0.0.0.0")
        reload_enabled = os.getenv("ENVIRONMENT") != "production"

        # Figure out the URL a human should actually open in a browser.
        render_url = os.getenv("RENDER_EXTERNAL_URL")  # Render sets this automatically in production
        if render_url:
            browse_url = render_url
        else:
            browse_url = f"http://localhost:{port}"

        print("=" * 60)
        print("🚀 Starting MindGuard Wellness Application")
        print("=" * 60)
        print(f"🔌 Server listening on: {host}:{port}  (bind address — do NOT open this in a browser)")
        print(f"🌐 Open THIS in your browser instead: {browse_url}")
        print(f"📝 API Docs: {browse_url}/docs")
        print(f"🔍 Health Check: {browse_url}/health")
        print("=" * 60)
        print("✅ Press CTRL+C to stop the server")
        print("=" * 60)

        uvicorn.run(
            "app:app",
            host=host,
            port=port,
            reload=reload_enabled,
            log_level="info"
        )
    else:
        print("❌ uvicorn not installed!")
        print("Please run: pip install uvicorn")
        sys.exit(1)