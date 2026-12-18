from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import models
from app.schemas import schemas
from app.anonymous_store import add_wishlist_product, get_session_id, get_wishlist as get_guest_wishlist, remove_wishlist_product
from .Oauth2 import getOptionalCurrentUser

router = APIRouter(prefix="/api/wishlist", tags=["Wishlist"])


@router.post("", response_model=schemas.WishListRead, status_code=201)
def add_to_wishlist(
    wishlist: schemas.WishlistCreate,
    db: Session = Depends(get_db),
    user=Depends(getOptionalCurrentUser),
    session_id: str | None = Header(default=None, alias="X-Session-Id"),
):
    if user is None:
        sid = get_session_id(session_id)
        product = db.query(models.Product).filter(models.Product.id == wishlist.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        if str(wishlist.product_id) in get_guest_wishlist(sid):
            raise HTTPException(status_code=400, detail="Product already in wishlist")
        add_wishlist_product(sid, wishlist.product_id)
        return {"id": wishlist.product_id, "user_id": 0, "product_id": wishlist.product_id}
    existing = (
        db.query(models.Wishlist)
        .filter(
            models.Wishlist.user_id == user.id,
            models.Wishlist.product_id == wishlist.product_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Product already in wishlist")
    item = models.Wishlist(user_id=user.id, product_id=wishlist.product_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("", response_model=list[schemas.WishListRead])
def get_wishlist(db: Session = Depends(get_db), user=Depends(getOptionalCurrentUser), session_id: str | None = Header(default=None, alias="X-Session-Id")):
    if user is not None:
        return db.query(models.Wishlist).filter(models.Wishlist.user_id == user.id).all()
    sid = get_session_id(session_id)
    return [{"id": int(product_id), "user_id": 0, "product_id": int(product_id)} for product_id in get_guest_wishlist(sid)]


@router.delete("/{product_id}", status_code=204)
def remove_from_wishlist(
    product_id: int,
    db: Session = Depends(get_db),
    user=Depends(getOptionalCurrentUser),
    session_id: str | None = Header(default=None, alias="X-Session-Id"),
):
    if user is None:
        sid = get_session_id(session_id)
        if str(product_id) not in get_guest_wishlist(sid):
            raise HTTPException(status_code=404, detail="Wishlist item not found")
        remove_wishlist_product(sid, product_id)
        return None
    item = (
        db.query(models.Wishlist)
        .filter(
            models.Wishlist.product_id == product_id,
            models.Wishlist.user_id == user.id,
        )
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Wishlist item not found")
    db.delete(item)
    db.commit()
    return None
