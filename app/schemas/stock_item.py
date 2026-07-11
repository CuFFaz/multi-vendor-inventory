from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field
from app.schemas.vendor import VendorSummary


class StockItemBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, examples=["Wireless Mouse"])
    sku: str = Field(..., min_length=1, max_length=100, examples=["WM-001"])
    description: str | None = Field(None, examples=["Ergonomic wireless mouse"])
    quantity: Decimal = Field(Decimal("0"), ge=0, examples=[100])
    unit: str = Field("pcs", max_length=50, examples=["pcs"])


class StockItemCreate(StockItemBase):
    pass


class StockItemUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = None
    quantity: Decimal | None = Field(None, ge=0)
    unit: str | None = Field(None, max_length=50)


class StockItemResponse(StockItemBase):
    id: int
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class StockItemWithVendors(StockItemResponse):
    vendors: list[VendorSummary] = []


class StockItemSummary(BaseModel):
    id: int
    name: str
    sku: str
    quantity: Decimal
    unit: str

    model_config = {"from_attributes": True}


class PaginatedStockItems(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[StockItemResponse]
