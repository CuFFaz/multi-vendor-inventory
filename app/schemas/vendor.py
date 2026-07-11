from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class VendorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, examples=["Acme Supplies"])
    contact_email: EmailStr = Field(..., examples=["contact@acme.com"])
    phone: str | None = Field(None, max_length=30, examples=["+91-9876543210"])
    is_active: bool = Field(True)


class VendorCreate(VendorBase):
    pass


class VendorUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=255)
    contact_email: EmailStr | None = None
    phone: str | None = Field(None, max_length=30)
    is_active: bool | None = None


class VendorResponse(VendorBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class VendorSummary(BaseModel):
    id: int
    name: str
    contact_email: str
    is_active: bool

    model_config = {"from_attributes": True}
