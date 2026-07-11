import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.routers import orders, stock, vendors

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Multi-Vendor Inventory System",
    description=(
        "A backend service for managing product inventory with many-to-many supplier relationships. "
        "Supports stock tracking, vendor management, and a structured purchase-order workflow.\n\n"
        "**Workflow:**\n"
        "1. Create stock items (`/api/v1/items`)\n"
        "2. Create vendors (`/api/v1/vendors`)\n"
        "3. Link vendors to items (`POST /api/v1/items/{id}/vendors/{vendor_id}`)\n"
        "4. Create purchase orders (`/api/v1/purchase-orders`) — vendor must be pre-linked\n"
        "5. Advance PO status (`PATCH /api/v1/purchase-orders/{id}/status`)"
    ),
    version=settings.APP_VERSION,
    contact={"name": "Vishal Jaiswar"},
    license_info={"name": "Assignment — Vishal Jaiswar"},
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api/v1"
app.include_router(stock.router, prefix=API_PREFIX)
app.include_router(vendors.router, prefix=API_PREFIX)
app.include_router(orders.router, prefix=API_PREFIX)


@app.get("/health", tags=["Health"], summary="Health check")
def health_check():
    """Returns service health status. Used by Docker and load balancers."""
    return {"status": "ok", "version": settings.APP_VERSION, "env": settings.APP_ENV}


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url)
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})
