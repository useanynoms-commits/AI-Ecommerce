"""Shared, concurrency-safe inventory operations."""

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import update

from app.models.models import Product


def decrement_stock(db: Session, product_id: int, quantity: int) -> None:
    """Atomically remove stock, failing if another request used it first."""
    result = db.execute(
        update(Product)
        .where(Product.id == product_id, Product.stock >= quantity)
        .values(stock=Product.stock - quantity)
        .execution_options(synchronize_session=False)
    )
    if result.rowcount == 1:
        return

    # A multi-item checkout may already have decremented other products.
    # Roll back all of them before returning the current stock to the caller.
    db.rollback()
    product = db.query(Product).filter(Product.id == product_id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="Product no longer exists")
    raise HTTPException(
        status_code=409,
        detail=f"Only {product.stock} of '{product.name}' is available now. Refresh your cart and try again.",
    )
