from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import __version__
from .config import SEED_DEMO, STATIC_DIR
from .database import Base, SessionLocal, engine
from .routers import auth, products, reports, sales
from .seed import seed_demo, seed_users


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        (seed_demo if SEED_DEMO else seed_users)(db)
    yield


app = FastAPI(
    title="RetailPulse API",
    version=__version__,
    description="POS e inventario para retail. Documentación interactiva en /docs.",
    lifespan=lifespan,
)

for router in (auth.router, products.router, sales.router, reports.router):
    app.include_router(router, prefix="/api")


@app.get("/api/health", tags=["meta"])
def health():
    return {"status": "ok", "version": __version__}


# El frontend (SPA) se sirve desde la raíz; debe montarse al final para no tapar /api ni /docs.
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
