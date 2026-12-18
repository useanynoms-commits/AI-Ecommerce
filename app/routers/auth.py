from fastapi import APIRouter, Depends, Header, HTTPException, status, Body
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from dotenv import load_dotenv
import os

from app.database import get_db
from app.models import models
from app.schemas import schemas
from ..utils import verifyPassword
from .Oauth2 import create_token, create_refresh_token, getCurrentUser
from app.anonymous_store import clear_guest_data, get_cart as get_guest_cart, get_session_id, get_wishlist as get_guest_wishlist

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/login", response_model=schemas.Token)
def login(
    user_credentials: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
    session_id: str | None = Header(default=None, alias="X-Session-Id"),
):
    user = (
        db.query(models.User)
        .filter(models.User.email == user_credentials.username)
        .first()
    )
    if not user or not verifyPassword(user_credentials.password, str(user.password)):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    access_token = create_token(data={"id": user.id, "role": user.role})
    new_refresh_token = create_refresh_token(data={"id": user.id, "role": user.role})
    user.refresh_token = new_refresh_token  # type: ignore[assignment]
    # Keep guest selections and merge them into the account on successful sign-in.
    if session_id:
        sid = get_session_id(session_id)
        try:
            guest_cart = get_guest_cart(sid)
            guest_wishlist = get_guest_wishlist(sid)
        except HTTPException as exc:
            # Redis outages should not lock customers out of an otherwise valid account.
            if exc.status_code != 503:
                raise
            guest_cart, guest_wishlist = {}, set()
        for product_id, quantity in guest_cart.items():
            product = db.query(models.Product).filter(models.Product.id == int(product_id)).first()
            if not product or product.stock <= 0:
                continue
            existing = db.query(models.Cart).filter(
                models.Cart.user_id == user.id, models.Cart.product_id == int(product_id)
            ).first()
            desired = min(product.stock, int(quantity) + (existing.quantity if existing else 0))
            if existing:
                existing.quantity = desired
            elif desired > 0:
                db.add(models.Cart(user_id=user.id, product_id=int(product_id), quantity=desired))
        for product_id in guest_wishlist:
            product_id = int(product_id)
            product = db.query(models.Product).filter(models.Product.id == product_id).first()
            existing = db.query(models.Wishlist).filter(
                models.Wishlist.user_id == user.id, models.Wishlist.product_id == product_id
            ).first()
            if product and not existing:
                db.add(models.Wishlist(user_id=user.id, product_id=product_id))
    db.commit()
    if session_id and (guest_cart or guest_wishlist):
        try:
            clear_guest_data(sid)
        except HTTPException as exc:
            if exc.status_code != 503:
                raise
    return {
        "access_token": access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer",
    }


@router.post("/refresh", response_model=schemas.Token)
def refresh_token_endpoint(
    token: str = Body(..., embed=True),
    db: Session = Depends(get_db),
):
    try:
        payload = jwt.decode(token, str(SECRET_KEY), algorithms=[str(ALGORITHM)])
        user_id = payload.get("id")
        user = db.query(models.User).filter(models.User.id == user_id).first()
        if not user or str(user.refresh_token) != token:
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        access_token = create_token(data={"id": user.id, "role": user.role})
        return {"access_token": access_token, "token_type": "bearer"}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")


@router.post("/logout")
def logout(user=Depends(getCurrentUser), db: Session = Depends(get_db)):
    user.refresh_token = None  # type: ignore[assignment]
    db.commit()
    return {"message": "Successfully logged out"}
