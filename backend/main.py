"""FastAPI main application entrypoint for Brew & Bloom."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from backend.core.config import settings
from backend.core.logging_config import logger
from backend.database.connection import check_db_connection
from backend.routers import (
    analytics,
    auth,
    customers,
    inventory,
    menu,
    notifications,
    orders,
    promos,
    reservations,
    reviews,
    ws,
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ok, msg = check_db_connection()
    if ok:
        logger.info("Brew & Bloom backend started. %s", msg)
    else:
        logger.warning("Brew & Bloom backend started in degraded DB mode: %s", msg)
    yield
    logger.info("Brew & Bloom backend shutting down.")


app = FastAPI(
    title="Brew & Bloom – Real-Time Café Management API",
    description="REST + WebSocket backend powering Brew & Bloom Customer and Admin applications.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(_request: Request, exc: SQLAlchemyError):
    logger.error("Database error: %s", str(exc))
    return JSONResponse(
        status_code=503,
        content={
            "detail": "Database is not reachable or not initialized yet. "
            "Verify your .env MySQL settings and run 'python -m backend.database.init_db'."
        },
    )


@app.get("/api/health", tags=["Health"])
def health_check():
    db_ok, db_msg = check_db_connection()
    return {
        "status": "ok" if db_ok else "degraded",
        "database": "connected" if db_ok else "disconnected",
        "db_configured": settings.is_db_configured,
        "message": db_msg,
    }


app.include_router(auth.router)
app.include_router(menu.router)
app.include_router(orders.router)
app.include_router(reservations.router)
app.include_router(inventory.router)
app.include_router(promos.router)
app.include_router(reviews.router)
app.include_router(customers.router)
app.include_router(notifications.router)
app.include_router(analytics.router)
app.include_router(ws.router)
