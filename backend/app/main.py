"""
RetentionAI - FastAPI Application
HR Decision Support System for Employee Churn Prediction
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import engine, Base
from .routers import auth_router, predict_router, retention_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup: Create database tables
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created")
    yield
    # Shutdown
    print("✓ Application shutdown")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="""
## RetentionAI - HR Decision Support System

RetentionAI helps HR professionals predict employee churn risk and generate 
personalized retention plans using Machine Learning and Generative AI.

### Features

- 🔐 **JWT Authentication** - Secure API access
- 📊 **Churn Prediction** - ML-powered probability estimation
- 🤖 **AI Retention Plans** - Personalized action recommendations
- 📈 **Prediction History** - Track all predictions

### Authentication

1. Register at `/auth/register`
2. Login at `/auth/login` to get a JWT token
3. Include token in `Authorization: Bearer <token>` header
    """,
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Next.js dev
        "http://localhost:3001",  # Alternative frontend port
        "http://frontend:3000",   # Docker frontend
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(predict_router)
app.include_router(retention_router)


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API health check."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy"}
