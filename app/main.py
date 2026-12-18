import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from .database import engine, SessionLocal
from .models import models
from .routers import (
    auth,
    users,
    product,
    categories,
    order,
    comment,
    ratings,
    search,
    addToCart,
    wishlists,
    checkout,
    ai,
    coupons,
    admin,
    theme,
    brand,
)

app = FastAPI(
    title="E-Commerce API",
    description="Advanced e-commerce platform with Stripe payment integration",
    version="1.0.0",
)

# CORS — include the deployed storefront plus local development and any extra
# origins supplied by the hosting environment (for previews or custom domains).
default_origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:5174",
    "http://127.0.0.1:3000",
    "https://ecomminutes.netlify.app",
]
configured_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]
origins = list(dict.fromkeys([*default_origins, *configured_origins]))
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables (use Alembic in production)
models.Base.metadata.create_all(bind=engine)
# Add any missing columns for tables that existed before model changes
from .migrate_db import migrate as _migrate_schema
if engine.dialect.name == "sqlite":
    _migrate_schema(engine)
else:
    print(f"[migrate] automatic column migration skipped for {engine.dialect.name}; use a database migration")

# Serve uploaded images
uploads_dir = Path("uploads")
uploads_dir.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")


@app.on_event("startup")
def warm_ai_catalog_memory():
    """Build the in-process product search map before the first chat request."""
    db = SessionLocal()
    try:
        from .ai.catalog_memory import refresh
        count = refresh(db)
        print(f"[ai] Catalog search memory ready with {count} products")
    except Exception as exc:
        print(f"[ai] Catalog search memory will build on first search: {exc}")
    finally:
        db.close()


@app.get("/health", tags=["Meta"])
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc
    return {"status": "ok", "database": "ok"}


# Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(product.router)
app.include_router(categories.router)
app.include_router(order.router)
app.include_router(comment.router)
app.include_router(ratings.router)
app.include_router(search.router)
app.include_router(addToCart.router)
app.include_router(wishlists.router)
app.include_router(checkout.router)
app.include_router(coupons.router)
app.include_router(ai.router)
app.include_router(admin.router)
app.include_router(theme.router)
app.include_router(brand.router)


