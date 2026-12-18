import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import StoreSetting
from app.routers.Oauth2 import require_roles


router = APIRouter(prefix="/api/theme", tags=["Store theme"])
THEME_KEY = "store_theme"
DEFAULT_THEME = {
    "button": "#303a45",
    "accent": "#687d8e",
    "header": "#ffffff",
    "background": "#f6f7f8",
    "section": "#eef1f3",
    "card": "#ffffff",
}
ALLOWED_COLORS = set(DEFAULT_THEME)


class ThemeUpdate(BaseModel):
    colors: dict[str, str]


def read_theme(db: Session) -> dict[str, str]:
    setting = db.query(StoreSetting).filter(StoreSetting.key == THEME_KEY).first()
    colors = {**DEFAULT_THEME, **(setting.value or {})} if setting else dict(DEFAULT_THEME)
    return {"colors": colors}


@router.get("")
def get_theme(db: Session = Depends(get_db)):
    return read_theme(db)


@router.put("")
def update_theme(payload: ThemeUpdate, db: Session = Depends(get_db), _=Depends(require_roles("admin", "seller"))):
    if not payload.colors or set(payload.colors) - ALLOWED_COLORS:
        raise HTTPException(status_code=422, detail="Choose colors from the available store sections.")
    if any(not re.fullmatch(r"#[0-9a-fA-F]{6}", value) for value in payload.colors.values()):
        raise HTTPException(status_code=422, detail="Colors must use six digit hex values.")

    colors = {**read_theme(db)["colors"], **{key: value.lower() for key, value in payload.colors.items()}}
    setting = db.query(StoreSetting).filter(StoreSetting.key == THEME_KEY).first()
    if setting:
        setting.value = colors
    else:
        db.add(StoreSetting(key=THEME_KEY, value=colors))
    db.commit()
    return {"colors": colors}
