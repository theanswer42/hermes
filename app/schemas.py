"""Pydantic schemas for request/response validation."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models import ItemStatus


# Product schemas
class ProductBase(BaseModel):
    """Base schema for Product."""

    name: str
    description: str | None = None


class ProductCreate(ProductBase):
    """Schema for creating a Product."""

    pass


class ProductUpdate(ProductBase):
    """Schema for updating a Product."""

    pass


class ProductResponse(ProductBase):
    """Schema for Product response."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Group schemas
class GroupBase(BaseModel):
    """Base schema for Group."""

    name: str
    description: str | None = None


class GroupCreate(GroupBase):
    """Schema for creating a Group."""

    pass


class GroupUpdate(GroupBase):
    """Schema for updating a Group."""

    pass


class GroupResponse(GroupBase):
    """Schema for Group response."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Item schemas
class ItemBase(BaseModel):
    """Base schema for Item."""

    product_id: int
    group_id: int | None = None
    purchase_date: datetime | None = None
    expiration_date: datetime | None = None
    status: ItemStatus = ItemStatus.AVAILABLE


class ItemCreate(ItemBase):
    """Schema for creating an Item."""

    pass


class ItemUpdate(BaseModel):
    """Schema for updating an Item."""

    group_id: int | None = None
    purchase_date: datetime | None = None
    expiration_date: datetime | None = None
    status: ItemStatus | None = None


class ItemResponse(ItemBase):
    """Schema for Item response."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ItemWithDetailsResponse(ItemResponse):
    """Schema for Item response with product details."""

    product: ProductResponse
    group: GroupResponse | None = None

    model_config = ConfigDict(from_attributes=True)
