from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.vendor import VendorCreate, VendorResponse, VendorUpdate
from app.services.vendor_service import VendorService

router = APIRouter(prefix="/vendors", tags=["Vendors"])


def get_service(db: Session = Depends(get_db)) -> VendorService:
    return VendorService(db)


@router.get("", summary="List all vendors")
def list_vendors(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Max records to return"),
    active_only: bool = Query(False, description="Filter to active vendors only"),
    service: VendorService = Depends(get_service),
):
    """
    Returns a paginated list of vendors.
    Use `active_only=true` to filter only active vendors.
    """
    total, vendors = service.list_vendors(skip=skip, limit=limit, active_only=active_only)
    return {"total": total, "skip": skip, "limit": limit, "items": vendors}


@router.post("", response_model=VendorResponse, status_code=status.HTTP_201_CREATED, summary="Create a vendor")
def create_vendor(payload: VendorCreate, service: VendorService = Depends(get_service)):
    """Creates a new vendor. Email must be unique."""
    return service.create_vendor(payload)


@router.get("/{vendor_id}", response_model=VendorResponse, summary="Get a vendor")
def get_vendor(vendor_id: int, service: VendorService = Depends(get_service)):
    """Fetch a single vendor by ID."""
    return service.get_vendor(vendor_id)


@router.patch("/{vendor_id}", response_model=VendorResponse, summary="Update a vendor")
def update_vendor(vendor_id: int, payload: VendorUpdate, service: VendorService = Depends(get_service)):
    """Partially update a vendor. Only provided fields are changed."""
    return service.update_vendor(vendor_id, payload)


@router.delete("/{vendor_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a vendor")
def delete_vendor(vendor_id: int, service: VendorService = Depends(get_service)):
    """Soft-deletes a vendor (data is retained but hidden)."""
    service.delete_vendor(vendor_id)
