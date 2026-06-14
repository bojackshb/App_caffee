from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db import engine, Base

# Routers
from app.routers import (
    sales,
    coffees,
    clients,
    analytics,
    predictions,
    reports,
    auth
)

# Crée les tables (dev uniquement)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Coffee BI API",
    description="API REST pour gestion Coffee BI (ventes, analytics, ML, rapports)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS (pour frontend React/Vue/etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # en prod → remplacer par ton domaine
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------
# ROUTERS
# -------------------------

app.include_router(auth.router,prefix="/api/v1/auth",tags=["Auth"])
app.include_router(sales.router, prefix="/api/v1/sales", tags=["Sales"])
app.include_router(coffees.router, prefix="/api/v1/coffees", tags=["Coffees"])
app.include_router(clients.router, prefix="/api/v1/clients", tags=["Clients"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(predictions.router, prefix="/api/v1/predictions", tags=["Predictions"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["Reports"])


# -------------------------
# ROOT
# -------------------------
@app.get("/")
def root():
    return {
        "message": "Coffee BI API is running 🚀",
        "docs": "/docs",
        "version": "1.0.0",
    }


# -------------------------
# HEALTH CHECK
# -------------------------
@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "coffee-bi-api"
    }