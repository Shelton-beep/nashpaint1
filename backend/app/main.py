from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import get_settings
from .db import Base, engine
from .routers import chat, products, upload, repaint, colors


settings = get_settings()

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.backend_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables
Base.metadata.create_all(bind=engine)

# Static files for uploaded images (dev only)
app.mount(
    "/static/uploads",
    StaticFiles(directory="backend/uploads"),
    name="uploads",
)

# Static files for repainted images (dev only)
app.mount(
    "/static/repaints",
    StaticFiles(directory="backend/repaints"),
    name="repaints",
)


app.include_router(products.router)
app.include_router(upload.router)
app.include_router(repaint.router)
app.include_router(colors.router)
app.include_router(chat.router)


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}


