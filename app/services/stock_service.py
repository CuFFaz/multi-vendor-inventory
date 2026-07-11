from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from app.exceptions import ConflictError, NotFoundError
from app.models.stock_item import StockItem
from app.models.vendor import Vendor
from app.schemas.stock_item import StockItemCreate, StockItemUpdate


class StockService:
    def __init__(self, db: Session):
        self.db = db

    def _get_active_or_raise(self, item_id: int) -> StockItem:
        item = (
            self.db.execute(
                select(StockItem)
                .options(selectinload(StockItem.vendors))
                .where(StockItem.id == item_id, StockItem.is_deleted == False)  # noqa: E712
            )
            .scalars()
            .first()
        )
        if not item:
            raise NotFoundError("StockItem", item_id)
        return item

    def list_items(self, skip: int = 0, limit: int = 20, search: str | None = None):
        query = select(StockItem).where(StockItem.is_deleted == False)  # noqa: E712
        if search:
            query = query.where(
                StockItem.name.ilike(f"%{search}%") | StockItem.sku.ilike(f"%{search}%")
            )
        total = self.db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
        items = self.db.execute(query.offset(skip).limit(limit)).scalars().all()
        return total, list(items)

    def get_item(self, item_id: int) -> StockItem:
        return self._get_active_or_raise(item_id)

    def create_item(self, payload: StockItemCreate) -> StockItem:
        existing = self.db.execute(
            select(StockItem).where(StockItem.sku == payload.sku, StockItem.is_deleted == False)  # noqa: E712
        ).scalars().first()
        if existing:
            raise ConflictError(f"A stock item with SKU '{payload.sku}' already exists.")

        item = StockItem(**payload.model_dump())
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def update_item(self, item_id: int, payload: StockItemUpdate) -> StockItem:
        item = self._get_active_or_raise(item_id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(item, field, value)
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete_item(self, item_id: int) -> None:
        item = self._get_active_or_raise(item_id)
        item.is_deleted = True
        self.db.commit()

    # --- Vendor association ---

    def link_vendor(self, item_id: int, vendor_id: int) -> StockItem:
        item = self._get_active_or_raise(item_id)
        vendor = self.db.get(Vendor, vendor_id)
        if not vendor or vendor.is_deleted:
            raise NotFoundError("Vendor", vendor_id)
        if vendor in item.vendors:
            raise ConflictError(f"Vendor id={vendor_id} is already linked to this item.")
        item.vendors.append(vendor)
        self.db.commit()
        self.db.refresh(item)
        return item

    def unlink_vendor(self, item_id: int, vendor_id: int) -> StockItem:
        item = self._get_active_or_raise(item_id)
        vendor = self.db.get(Vendor, vendor_id)
        if not vendor or vendor.is_deleted:
            raise NotFoundError("Vendor", vendor_id)
        if vendor not in item.vendors:
            raise ConflictError(f"Vendor id={vendor_id} is not linked to this item.")
        item.vendors.remove(vendor)
        self.db.commit()
        self.db.refresh(item)
        return item

    def get_item_vendors(self, item_id: int) -> list[Vendor]:
        item = self._get_active_or_raise(item_id)
        return item.vendors
