from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.purchase_order import POStatus
from app.schemas.purchase_order import (
    PaginatedPurchaseOrders,
    PurchaseOrderCreate,
    PurchaseOrderResponse,
    PurchaseOrderStatusUpdate,
)
from app.services.order_service import OrderService

router = APIRouter(prefix="/purchase-orders", tags=["Purchase Orders"])


def get_service(db: Session = Depends(get_db)) -> OrderService:
    return OrderService(db)


@router.get("", response_model=PaginatedPurchaseOrders, summary="List purchase orders")
def list_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: POStatus | None = Query(None, description="Filter by status"),
    stock_item_id: int | None = Query(None, description="Filter by stock item"),
    service: OrderService = Depends(get_service),
):
    """Returns a paginated list of purchase orders with optional filters."""
    total, orders = service.list_orders(skip=skip, limit=limit, status=status, stock_item_id=stock_item_id)
    return {"total": total, "skip": skip, "limit": limit, "items": orders}


@router.post(
    "",
    response_model=PurchaseOrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a purchase order",
)
def create_order(payload: PurchaseOrderCreate, service: OrderService = Depends(get_service)):
    """
    Creates a Purchase Order for a stock item.

    **Business rule**: The chosen vendor must already be linked to the stock item.
    Use `POST /items/{id}/vendors/{vendor_id}` to link vendors first.

    Status flow: `pending → approved → fulfilled` or `pending/approved → cancelled`
    """
    return service.create_order(payload)


@router.get("/{po_id}", response_model=PurchaseOrderResponse, summary="Get a purchase order")
def get_order(po_id: int, service: OrderService = Depends(get_service)):
    """Fetch a single purchase order by ID."""
    return service.get_order(po_id)


@router.patch("/{po_id}/status", response_model=PurchaseOrderResponse, summary="Update PO status")
def update_status(po_id: int, payload: PurchaseOrderStatusUpdate, service: OrderService = Depends(get_service)):
    """
    Advances or cancels a Purchase Order.

    Valid transitions:
    - `pending` → `approved` or `cancelled`
    - `approved` → `fulfilled` or `cancelled`
    - `fulfilled` / `cancelled` → terminal (no further changes)
    """
    return service.update_status(po_id, payload)
