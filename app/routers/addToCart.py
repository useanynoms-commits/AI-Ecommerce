from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import models
from app.schemas import schemas
from app.anonymous_store import clear_cart as clear_guest_cart, get_cart as get_guest_cart, get_session_id, remove_cart_product, set_cart_quantity
from .Oauth2 import getOptionalCurrentUser

router = APIRouter(prefix="/api/cart", tags=["Cart"])


def _reserved_qty_other_items(db: Session, user_id: int, product_id: int, exclude_cart_id: int | None = None):
    """How much of this product is already in the user's cart (excluding a given row)."""
    q = db.query(models.Cart).filter(
        models.Cart.user_id == user_id, models.Cart.product_id == product_id
    )
    if exclude_cart_id is not None:
        q = q.filter(models.Cart.id != exclude_cart_id)
    return sum(c.quantity for c in q.all())


@router.post("", response_model=schemas.CartRead, status_code=201)
def add_to_cart(
    item: schemas.CartCreate,
    db: Session = Depends(get_db),
    user=Depends(getOptionalCurrentUser),
    session_id: str | None = Header(default=None, alias="X-Session-Id"),
):
    product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if product.stock <= 0:
        raise HTTPException(status_code=409, detail="This product is out of stock. Refresh the page to see current availability.")

    if user is None:
        sid = get_session_id(session_id)
        cart = get_guest_cart(sid)
        current = int(cart.get(str(item.product_id), 0))
        desired = current + item.quantity
        if desired > product.stock:
            raise HTTPException(status_code=409, detail=f"Only {product.stock} in stock (you already have {current} in cart).")
        set_cart_quantity(sid, item.product_id, desired)
        return {"id": item.product_id, "user_id": 0, "product_id": item.product_id, "quantity": desired}

    existing_items = (
        db.query(models.Cart)
        .filter(models.Cart.user_id == user.id, models.Cart.product_id == item.product_id)
        .order_by(models.Cart.id)
        .all()
    )
    current = sum(existing.quantity for existing in existing_items)
    desired = current + item.quantity
    if desired > product.stock:
        raise HTTPException(
            status_code=409,
            detail=f"Only {product.stock} in stock (you already have {current} in cart).",
        )

    if existing_items:
        existing = existing_items[0]
        existing.quantity = desired  # type: ignore[assignment]
        for duplicate in existing_items[1:]:
            db.delete(duplicate)
        db.commit()
        db.refresh(existing)
        return existing
    new_item = models.Cart(user_id=user.id, product_id=item.product_id, quantity=item.quantity)
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item


@router.get("", response_model=list[schemas.CartRead])
def get_cart(db: Session = Depends(get_db), user=Depends(getOptionalCurrentUser), session_id: str | None = Header(default=None, alias="X-Session-Id")):
    if user is not None:
        rows = (
            db.query(models.Cart, models.Product)
            .outerjoin(models.Product, models.Product.id == models.Cart.product_id)
            .filter(models.Cart.user_id == user.id)
            .all()
        )
        return [_cart_snapshot(cart, product) for cart, product in rows]
    sid = get_session_id(session_id)
    guest_items = get_guest_cart(sid)
    product_ids = [int(product_id) for product_id in guest_items]
    products = {
        product.id: product
        for product in db.query(models.Product).filter(models.Product.id.in_(product_ids)).all()
    } if product_ids else {}
    return [
        _cart_snapshot(
            {"id": product_id, "user_id": 0, "product_id": product_id, "quantity": int(quantity)},
            products.get(product_id),
        )
        for product_id, quantity in ((int(key), value) for key, value in guest_items.items())
    ]


def _cart_snapshot(cart, product):
    """Return cart quantities with current catalog data in one API response."""
    if isinstance(cart, dict):
        result = dict(cart)
    else:
        result = {"id": cart.id, "user_id": cart.user_id, "product_id": cart.product_id, "quantity": cart.quantity}
    result.update({
        "product_name": product.name if product else None,
        "product_price": product.price if product else None,
        "product_stock": product.stock if product else None,
        "product_image_url": product.image_url if product else None,
    })
    return result


@router.put("/{cart_id}", response_model=schemas.CartRead)
def update_cart_item(
    cart_id: int,
    update: schemas.CartUpdate,
    db: Session = Depends(get_db),
    user=Depends(getOptionalCurrentUser),
    session_id: str | None = Header(default=None, alias="X-Session-Id"),
):
    if user is None:
        sid = get_session_id(session_id)
        product = db.query(models.Product).filter(models.Product.id == cart_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Cart item not found")
        if update.quantity > product.stock:
            raise HTTPException(status_code=409, detail=f"Only {product.stock} in stock.")
        if str(cart_id) not in get_guest_cart(sid):
            raise HTTPException(status_code=404, detail="Cart item not found")
        set_cart_quantity(sid, cart_id, update.quantity)
        return {"id": cart_id, "user_id": 0, "product_id": cart_id, "quantity": update.quantity}
    item = (
        db.query(models.Cart)
        .filter(models.Cart.id == cart_id, models.Cart.user_id == user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product no longer exists")
    other_quantity = _reserved_qty_other_items(db, user.id, item.product_id, exclude_cart_id=item.id)
    available_for_item = max(0, product.stock - other_quantity)
    if update.quantity > available_for_item:
        raise HTTPException(
            status_code=409, detail=f"Only {available_for_item} available after other units in your cart."
        )
    item.quantity = update.quantity  # type: ignore[assignment]
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{cart_id}", status_code=204)
def delete_cart_item(
    cart_id: int,
    db: Session = Depends(get_db),
    user=Depends(getOptionalCurrentUser),
    session_id: str | None = Header(default=None, alias="X-Session-Id"),
):
    if user is None:
        sid = get_session_id(session_id)
        if str(cart_id) not in get_guest_cart(sid):
            raise HTTPException(status_code=404, detail="Cart item not found")
        remove_cart_product(sid, cart_id)
        return None
    item = (
        db.query(models.Cart)
        .filter(models.Cart.id == cart_id, models.Cart.user_id == user.id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    db.delete(item)
    db.commit()
    return None


@router.delete("", status_code=204)
def clear_cart(db: Session = Depends(get_db), user=Depends(getOptionalCurrentUser), session_id: str | None = Header(default=None, alias="X-Session-Id")):
    if user is None:
        clear_guest_cart(get_session_id(session_id))
        return None
    db.query(models.Cart).filter(models.Cart.user_id == user.id).delete()
    db.commit()
    return None
