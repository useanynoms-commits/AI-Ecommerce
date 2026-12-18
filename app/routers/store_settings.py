from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import StoreSettings
from app.routers.Oauth2 import require_roles

router = APIRouter(prefix="/api/store-settings", tags=["Store settings"])
SETTINGS_FIELDS = ("brand", "tagline", "logo", "accent", "surface", "font", "corners")


class StoreSettingsPayload(BaseModel):
    brand: str = Field(min_length=1, max_length=60)
    tagline: str = Field(max_length=120)
    logo: str = Field(default="", max_length=1000)
    accent: str = Field(pattern=r"^#[0-9a-fA-F]{6}$")
    surface: str = Field(pattern=r"^#[0-9a-fA-F]{6}$")
    font: str = Field(pattern=r"^(sans|serif|rounded)$")
    corners: str = Field(pattern=r"^(square|soft|rounded)$")


def _get_or_create(db: Session) -> StoreSettings:
    settings = db.query(StoreSettings).filter(StoreSettings.id == 1).first()
    if settings is None:
        settings = StoreSettings(id=1)
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


@router.get("")
def get_store_settings(db: Session = Depends(get_db)):
    settings = _get_or_create(db)
    return {key: getattr(settings, key) for key in SETTINGS_FIELDS}


@router.put("")
def update_store_settings(
    payload: StoreSettingsPayload,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "seller")),
):
    settings = _get_or_create(db)
    for key, value in payload.dict().items():
        setattr(settings, key, value)
    db.commit()
    db.refresh(settings)
    return {key: getattr(settings, key) for key in SETTINGS_FIELDS}
