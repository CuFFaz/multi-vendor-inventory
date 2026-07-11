from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from app.models.purchase_order import POStatus
from app.schemas.stock_item import StockItemSummary
from app.schemas.vendor import VendorSummary


class PurchaseOrderCreate(BaseModel):
    stock_item_id: int = Field(..., examples=[1])
    vendor_id: int = Field(..., examples=[2])
    quantity: Decimal = Field(..., gt=0, examples=[50])
    notes: str | None = Field(None, examples=["Urgent delivery required"])


class PurchaseOrderStatusUpdate(BaseModel):
    status: POStatus = Field(..., examples=[POStatus.APPROVED])


class PurchaseOrderResponse(BaseModel):
    id: int
    stock_item_id: int
    vendor_id: int
    quantity: Decimal
    status: POStatus
    notes: str | None
    created_at: datetime
    updated_at: datetime
    stock_item: StockItemSummary
    vendor: VendorSummary

    model_config = {"from_attributes": True}


class PaginatedPurchaseOrders(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[PurchaseOrderResponse]
