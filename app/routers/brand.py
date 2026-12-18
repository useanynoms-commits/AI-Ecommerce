import base64
import binascii
import re
import xml.etree.ElementTree as ET

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import StoreSetting
from app.routers.Oauth2 import require_roles


router = APIRouter(prefix="/api/brand", tags=["Store brand"])
BRAND_KEY = "store_brand"
DEFAULT_BRAND = {"name": "E-Commerce", "logo_data_url": None}
MAX_LOGO_BYTES = 900_000
LOGO_DATA_URL = re.compile(r"^data:(image/png|image/jpeg|image/svg\+xml);base64,([A-Za-z0-9+/=\r\n]+)$")


class BrandUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    logo_data_url: str | None = Field(default=None, max_length=1_300_000)


def read_brand(db: Session) -> dict:
    setting = db.query(StoreSetting).filter(StoreSetting.key == BRAND_KEY).first()
    return {**DEFAULT_BRAND, **(setting.value or {})} if setting else dict(DEFAULT_BRAND)


@router.get("")
def get_brand(db: Session = Depends(get_db)):
    return read_brand(db)


@router.put("")
def update_brand(payload: BrandUpdate, db: Session = Depends(get_db), _=Depends(require_roles("admin", "seller"))):
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Enter a brand name.")

    logo = payload.logo_data_url
    if logo is not None:
        match = LOGO_DATA_URL.fullmatch(logo)
        if not match:
            raise HTTPException(status_code=422, detail="Upload a PNG, JPG, or SVG logo.")
        mime, encoded = match.groups()
        try:
            content = base64.b64decode(encoded, validate=True)
        except (binascii.Error, ValueError):
            raise HTTPException(status_code=422, detail="The logo file could not be read.")
        if not content or len(content) > MAX_LOGO_BYTES:
            raise HTTPException(status_code=413, detail="Logo files must be smaller than 900 KB.")
        if mime == "image/png" and not content.startswith(b"\x89PNG\r\n\x1a\n"):
            raise HTTPException(status_code=422, detail="The uploaded file is not a valid PNG image.")
        if mime == "image/jpeg" and not content.startswith(b"\xff\xd8\xff"):
            raise HTTPException(status_code=422, detail="The uploaded file is not a valid JPG image.")
        if mime == "image/svg+xml":
            try:
                root = ET.fromstring(content)
            except ET.ParseError:
                raise HTTPException(status_code=422, detail="The uploaded SVG is not valid XML.")
            if root.tag.split("}")[-1].lower() != "svg":
                raise HTTPException(status_code=422, detail="The uploaded file is not an SVG logo.")
            for element in root.iter():
                if element.tag.split("}")[-1].lower() in {"script", "foreignobject", "iframe", "object", "embed"}:
                    raise HTTPException(status_code=422, detail="SVG logos cannot contain active content.")
                for attr, value in element.attrib.items():
                    attr_name = attr.split("}")[-1].lower()
                    lowered = value.strip().lower()
                    if attr_name.startswith("on") or (attr_name in {"href", "src"} and lowered and not lowered.startswith("#")) or "url(" in lowered or "@import" in lowered:
                        raise HTTPException(status_code=422, detail="SVG logos cannot contain scripts or external resources.")
            content = ET.tostring(root, encoding="utf-8", xml_declaration=True)
            logo = f"data:image/svg+xml;base64,{base64.b64encode(content).decode('ascii')}"

    value = {"name": name, "logo_data_url": logo}
    setting = db.query(StoreSetting).filter(StoreSetting.key == BRAND_KEY).first()
    if setting:
        setting.value = value
    else:
        db.add(StoreSetting(key=BRAND_KEY, value=value))
    db.commit()
    return value
