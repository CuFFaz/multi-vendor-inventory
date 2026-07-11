from sqlalchemy import Column, ForeignKey, Integer, Table
from app.database import Base

# Many-to-many join table: a stock item can have many approved vendors
# and a vendor can supply many stock items.
stock_item_vendors = Table(
    "stock_item_vendors",
    Base.metadata,
    Column("stock_item_id", Integer, ForeignKey("stock_items.id", ondelete="CASCADE"), primary_key=True),
    Column("vendor_id", Integer, ForeignKey("vendors.id", ondelete="CASCADE"), primary_key=True),
)
