from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship
from app.database import Base
from app.models.associations import stock_item_vendors


class StockItem(Base):
    __tablename__ = "stock_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    sku = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    quantity = Column(Numeric(10, 2), nullable=False, default=0)
    unit = Column(String(50), nullable=False, default="pcs")
    is_deleted = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    vendors = relationship("Vendor", secondary=stock_item_vendors, back_populates="stock_items")
    purchase_orders = relationship("PurchaseOrder", back_populates="stock_item")
