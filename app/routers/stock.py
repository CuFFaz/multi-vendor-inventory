from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.stock_item import (
    PaginatedStockItems,
    StockItemCreate,
    StockItemResponse,
    StockItemUpdate,
    StockItemWithVendors,
)
from app.schemas.vendor import VendorResponse
from app.services.stock_service import StockService

router = APIRouter(prefix="/items", tags=["Stock Items"])


def get_service(db: Session = Depends(get_db)) -> StockService:
    return StockService(db)


@router.get("", response_model=PaginatedStockItems, summary="List stock items")
def list_items(
    skip: int = Query(0, ge=0, description="Records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max records to return"),
    search: str | None = Query(None, description="Search by name or SKU"),
    service: StockService = Depends(get_service),
):
    """Returns a paginated list of active stock items. Supports search by name or SKU."""
    total, items = service.list_items(skip=skip, limit=limit, search=search)
    return {"total": total, "skip": skip, "limit": limit, "items": items}


@router.post("", response_model=StockItemResponse, status_code=status.HTTP_201_CREATED, summary="Create a stock item")
def create_item(payload: StockItemCreate, service: StockService = Depends(get_service)):
    """Creates a new stock item. SKU must be unique."""
    return service.create_item(payload)


@router.get("/{item_id}", response_model=StockItemWithVendors, summary="Get a stock item")
def get_item(item_id: int, service: StockService = Depends(get_service)):
    """Fetch a single stock item with its linked vendors."""
    return service.get_item(item_id)


@router.patch("/{item_id}", response_model=StockItemResponse, summary="Update a stock item")
def update_item(item_id: int, payload: StockItemUpdate, service: StockService = Depends(get_service)):
    """Partially update a stock item. SKU is not updatable."""
    return service.update_item(item_id, payload)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a stock item")
def delete_item(item_id: int, service: StockService = Depends(get_service)):
    """Soft-deletes a stock item."""
    service.delete_item(item_id)


# --- Vendor association sub-routes ---

@router.get("/{item_id}/vendors", response_model=list[VendorResponse], summary="List approved vendors for an item")
def get_item_vendors(item_id: int, service: StockService = Depends(get_service)):
    """Returns all vendors approved/linked to this stock item."""
    return service.get_item_vendors(item_id)


@router.post(
    "/{item_id}/vendors/{vendor_id}",
    response_model=StockItemWithVendors,
    status_code=status.HTTP_200_OK,
    summary="Link a vendor to a stock item",
)
def link_vendor(item_id: int, vendor_id: int, service: StockService = Depends(get_service)):
    """
    Approves a vendor for a stock item by creating the many-to-many association.
    Only linked vendors can be selected when creating a Purchase Order for this item.
    """
    return service.link_vendor(item_id, vendor_id)


@router.delete(
    "/{item_id}/vendors/{vendor_id}",
    response_model=StockItemWithVendors,
    summary="Unlink a vendor from a stock item",
)
def unlink_vendor(item_id: int, vendor_id: int, service: StockService = Depends(get_service)):
    """Removes the vendor approval from a stock item."""
    return service.unlink_vendor(item_id, vendor_id)
