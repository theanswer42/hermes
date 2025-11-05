"""API routes for Item management."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Item, ItemStatus, Product
from app.schemas import ItemCreate, ItemResponse, ItemUpdate, ItemWithDetailsResponse

router = APIRouter(prefix="/items", tags=["items"])


@router.post("/", response_model=ItemResponse, status_code=201)
def create_item(item: ItemCreate, db: Session = Depends(get_db)):
    """Create a new item."""
    # Verify product exists
    product = db.query(Product).filter(Product.id == item.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db_item = Item(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.get("/", response_model=list[ItemWithDetailsResponse])
def list_items(
    skip: int = 0,
    limit: int = 100,
    group_id: int | None = None,
    status: ItemStatus | None = None,
    product_name: str | None = None,
    expiring_before: datetime | None = None,
    order_by: str = Query("expiration_date", pattern="^(expiration_date|purchase_date|id)$"),
    order: str = Query("asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    """
    List items with filtering and ordering options.

    - **group_id**: Filter by group
    - **status**: Filter by status (available, consumed, expired)
    - **product_name**: Filter by product name (partial match)
    - **expiring_before**: Filter items expiring before this date
    - **order_by**: Sort by field (expiration_date, purchase_date, id)
    - **order**: Sort direction (asc, desc)
    """
    query = db.query(Item).options(joinedload(Item.product), joinedload(Item.group))

    # Apply filters
    if group_id is not None:
        query = query.filter(Item.group_id == group_id)

    if status:
        query = query.filter(Item.status == status)

    if product_name:
        query = query.join(Product).filter(Product.name.ilike(f"%{product_name}%"))

    if expiring_before:
        query = query.filter(Item.expiration_date.isnot(None)).filter(
            Item.expiration_date < expiring_before
        )

    # Apply ordering
    order_column = getattr(Item, order_by)
    if order == "desc":
        query = query.order_by(order_column.desc())
    else:
        query = query.order_by(order_column.asc())

    items = query.offset(skip).limit(limit).all()
    return items


@router.get("/expiring-soon", response_model=list[ItemWithDetailsResponse])
def get_expiring_soon(days: int = 30, db: Session = Depends(get_db)):
    """
    Get items expiring within the specified number of days.

    - **days**: Number of days to look ahead (default: 30)
    """
    from datetime import timedelta

    cutoff_date = datetime.now() + timedelta(days=days)

    items = (
        db.query(Item)
        .options(joinedload(Item.product), joinedload(Item.group))
        .filter(Item.expiration_date.isnot(None))
        .filter(Item.expiration_date <= cutoff_date)
        .filter(Item.status == ItemStatus.AVAILABLE)
        .order_by(Item.expiration_date.asc())
        .all()
    )

    return items


@router.get("/{item_id}", response_model=ItemWithDetailsResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    """Get a specific item by ID."""
    item = (
        db.query(Item)
        .options(joinedload(Item.product), joinedload(Item.group))
        .filter(Item.id == item_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.put("/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item: ItemUpdate, db: Session = Depends(get_db)):
    """Update an item."""
    db_item = db.query(Item).filter(Item.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")

    # Only update fields that are provided
    for key, value in item.model_dump(exclude_unset=True).items():
        setattr(db_item, key, value)

    db.commit()
    db.refresh(db_item)
    return db_item


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    """Delete an item."""
    db_item = db.query(Item).filter(Item.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Item not found")

    db.delete(db_item)
    db.commit()
    return None
