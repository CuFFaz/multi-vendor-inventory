from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.exceptions import ConflictError, NotFoundError
from app.models.vendor import Vendor
from app.schemas.vendor import VendorCreate, VendorUpdate


class VendorService:
    def __init__(self, db: Session):
        self.db = db

    def _get_active_or_raise(self, vendor_id: int) -> Vendor:
        vendor = self.db.execute(
            select(Vendor).where(Vendor.id == vendor_id, Vendor.is_deleted == False)  # noqa: E712
        ).scalars().first()
        if not vendor:
            raise NotFoundError("Vendor", vendor_id)
        return vendor

    def list_vendors(self, skip: int = 0, limit: int = 20, active_only: bool = False):
        query = select(Vendor).where(Vendor.is_deleted == False)  # noqa: E712
        if active_only:
            query = query.where(Vendor.is_active == True)  # noqa: E712
        total = self.db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
        vendors = self.db.execute(query.offset(skip).limit(limit)).scalars().all()
        return total, list(vendors)

    def get_vendor(self, vendor_id: int) -> Vendor:
        return self._get_active_or_raise(vendor_id)

    def create_vendor(self, payload: VendorCreate) -> Vendor:
        existing = self.db.execute(
            select(Vendor).where(Vendor.contact_email == payload.contact_email, Vendor.is_deleted == False)  # noqa: E712
        ).scalars().first()
        if existing:
            raise ConflictError(f"A vendor with email '{payload.contact_email}' already exists.")

        vendor = Vendor(**payload.model_dump())
        self.db.add(vendor)
        self.db.commit()
        self.db.refresh(vendor)
        return vendor

    def update_vendor(self, vendor_id: int, payload: VendorUpdate) -> Vendor:
        vendor = self._get_active_or_raise(vendor_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(vendor, field, value)
        self.db.commit()
        self.db.refresh(vendor)
        return vendor

    def delete_vendor(self, vendor_id: int) -> None:
        vendor = self._get_active_or_raise(vendor_id)
        vendor.is_deleted = True
        self.db.commit()
