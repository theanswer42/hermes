"""Main FastAPI application."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.database import init_db
from app.routers import groups, items, products


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    init_db()
    yield


app = FastAPI(
    title="Inventory Management System",
    description="API for managing pantry inventory items",
    version="0.1.0",
    lifespan=lifespan,
)

# Include routers
app.include_router(products.router, prefix="/api")
app.include_router(groups.router, prefix="/api")
app.include_router(items.router, prefix="/api")

# Templates
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Render the home page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/products", response_class=HTMLResponse)
async def products_page(request: Request):
    """Render the products page."""
    return templates.TemplateResponse("products.html", {"request": request})


@app.get("/groups", response_class=HTMLResponse)
async def groups_page(request: Request):
    """Render the groups page."""
    return templates.TemplateResponse("groups.html", {"request": request})


@app.get("/items", response_class=HTMLResponse)
async def items_page(request: Request):
    """Render the items page."""
    return templates.TemplateResponse("items.html", {"request": request})
