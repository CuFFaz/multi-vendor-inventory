from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from app.exceptions import BadRequestError, NotFoundError, VendorNotLinkedError
from app.models.purchase_order import POStatus, PurchaseOrder
from app.models.stock_item import StockItem
from app.models.vendor import Vendor
from app.schemas.purchase_order import PurchaseOrderCreate, PurchaseOrderStatusUpdate

# Valid status transitions: current -> allowed next states
_ALLOWED_TRANSITIONS: dict[POStatus, set[POStatus]] = {
    POStatus.PENDING: {POStatus.APPROVED, POStatus.CANCELLED},
    POStatus.APPROVED: {POStatus.FULFILLED, POStatus.CANCELLED},
    POStatus.FULFILLED: set(),
    POStatus.CANCELLED: set(),
}


class OrderService:
    def __init__(self, db: Session):
        self.db = db

    def _get_po_or_raise(self, po_id: int) -> PurchaseOrder:
        po = (
            self.db.execute(
                select(PurchaseOrder)
                .options(
                    selectinload(PurchaseOrder.stock_item),
                    selectinload(PurchaseOrder.vendor),
                )
                .where(PurchaseOrder.id == po_id)
            )
            .scalars()
            .first()
        )
        if not po:
            raise NotFoundError("PurchaseOrder", po_id)
        return po

    def list_orders(
        self,
        skip: int = 0,
        limit: int = 20,
        status: POStatus | None = None,
        stock_item_id: int | None = None,
    ):
        query = select(PurchaseOrder).options(
            selectinload(PurchaseOrder.stock_item),
            selectinload(PurchaseOrder.vendor),
        )
        if status:
            query = query.where(PurchaseOrder.status == status)
        if stock_item_id:
            query = query.where(PurchaseOrder.stock_item_id == stock_item_id)

        total = self.db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
        orders = self.db.execute(query.offset(skip).limit(limit)).scalars().all()
        return total, list(orders)

    def get_order(self, po_id: int) -> PurchaseOrder:
        return self._get_po_or_raise(po_id)

    def create_order(self, payload: PurchaseOrderCreate) -> PurchaseOrder:
        # Validate stock item exists
        item = self.db.execute(
            select(StockItem).where(StockItem.id == payload.stock_item_id, StockItem.is_deleted == False)  # noqa: E712
        ).scalars().first()
        if not item:
            raise NotFoundError("StockItem", payload.stock_item_id)

        # Validate vendor exists
        vendor = self.db.execute(
            select(Vendor).where(Vendor.id == payload.vendor_id, Vendor.is_deleted == False)  # noqa: E712
        ).scalars().first()
        if not vendor:
            raise NotFoundError("Vendor", payload.vendor_id)

        # Core business rule: vendor must be linked to this stock item
        linked_vendor_ids = {v.id for v in item.vendors}
        if payload.vendor_id not in linked_vendor_ids:
            raise VendorNotLinkedError(payload.vendor_id, payload.stock_item_id)

        po = PurchaseOrder(
            stock_item_id=payload.stock_item_id,
            vendor_id=payload.vendor_id,
            quantity=payload.quantity,
            notes=payload.notes,
        )
        self.db.add(po)
        self.db.commit()
        return self._get_po_or_raise(po.id)

    def update_status(self, po_id: int, payload: PurchaseOrderStatusUpdate) -> PurchaseOrder:
        po = self._get_po_or_raise(po_id)
        allowed = _ALLOWED_TRANSITIONS[po.status]
        if payload.status not in allowed:
            raise BadRequestError(
                f"Cannot transition PO from '{po.status}' to '{payload.status}'. "
                f"Allowed transitions: {[s.value for s in allowed] or 'none (terminal state)'}."
            )
        po.status = payload.status
        self.db.commit()
        return self._get_po_or_raise(po_id)
