# api/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from api.routes import font, tasks, preview
from api.models.schemas import ErrorResponse

# Create FastAPI app
app = FastAPI(
    title="Font Generation API",
    description="Generate fonts from screenshots",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(font.router)
app.include_router(tasks.router)
app.include_router(preview.router)


@app.get("/")
async def root():
    """Health check."""
    return {"status": "ok", "service": "font-generation-api"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return ErrorResponse(
        error=exc.detail if isinstance(exc.detail, str) else "HTTP Error",
        message=str(exc.detail),
        details=getattr(exc, 'details', None)
    ).dict()


if __name__ == "__main__":
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
