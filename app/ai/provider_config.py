"""Encrypted provider configuration with migration from the previous Gemini setting."""
import base64
import hashlib
import json
import os

from cryptography.fernet import Fernet
from dotenv import load_dotenv
from sqlalchemy.orm import Session

from app.ai.keyvault import decrypt_api_key, encrypt_api_key
from app.models.models import AIProviderConfig, StoreSetting

load_dotenv()

SETTING_KEY = "ai_provider_config"
DEFAULT_GEMINI_MODEL = "auto"
DEFAULT_GEMINI_FALLBACKS = [
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
]


def _legacy_cipher() -> Fernet:
    """Read keys saved by the previous Gemini-only settings implementation."""
    secret = os.getenv("SECRET_KEY")
    if not secret:
        raise RuntimeError("SECRET_KEY is not configured")
    key = base64.urlsafe_b64encode(hashlib.sha256(secret.encode("utf-8")).digest())
    return Fernet(key)


def _legacy_config(db: Session) -> dict:
    row = db.query(StoreSetting).filter(StoreSetting.key == SETTING_KEY).first()
    raw = row.value if row and isinstance(row.value, dict) else {}
    encrypted = raw.get("encrypted_keys", {})
    keys = {}
    try:
        cipher = _legacy_cipher()
        for provider, value in encrypted.items():
            if value:
                keys[provider] = cipher.decrypt(value.encode()).decode()
    except Exception:
        keys = {}
    keys.setdefault("gemini", os.getenv("GEMINI_API_KEY", ""))
    return {"models": {"gemini": raw.get("models", {}).get("gemini", DEFAULT_GEMINI_MODEL)}, "keys": keys}


def get_provider_config(db: Session) -> dict:
    row = db.query(AIProviderConfig).filter(AIProviderConfig.id == 1).first()
    if row:
        try:
            fallbacks = json.loads(row.fallback_models or "[]")
        except (TypeError, json.JSONDecodeError):
            fallbacks = []
        if not isinstance(fallbacks, list):
            fallbacks = []
        return {
            "provider": row.provider,
            "model": row.model,
            "fallback_models": fallbacks,
            "api_key": decrypt_api_key(row.encrypted_api_key),
            "key_source": "admin",
            "key_saved": True,
            "configured": True,
        }

    legacy = _legacy_config(db)
    if legacy["keys"].get("gemini"):
        return {
            "provider": "gemini",
            "model": legacy["models"].get("gemini") or DEFAULT_GEMINI_MODEL,
            "fallback_models": DEFAULT_GEMINI_FALLBACKS.copy(),
            "api_key": legacy["keys"]["gemini"],
            "key_source": "admin" if _has_legacy_admin_key(db) else "environment",
            "key_saved": _has_legacy_admin_key(db),
            "configured": True,
        }

    groq_key = os.getenv("GROQ_API_KEY", "")
    if groq_key:
        return {
            "provider": "groq", "model": os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
            "fallback_models": [], "api_key": groq_key, "key_source": "environment",
            "key_saved": False, "configured": True,
        }
    return {
        "provider": "gemini", "model": DEFAULT_GEMINI_MODEL,
        "fallback_models": DEFAULT_GEMINI_FALLBACKS.copy(), "api_key": "",
        "key_source": "none", "key_saved": False, "configured": False,
    }


def _has_legacy_admin_key(db: Session) -> bool:
    row = db.query(StoreSetting).filter(StoreSetting.key == SETTING_KEY).first()
    return bool(row and isinstance(row.value, dict) and row.value.get("encrypted_keys", {}).get("gemini"))


def llm_options(db: Session) -> dict:
    config = get_provider_config(db)
    if not config["configured"]:
        return {}
    return {key: config[key] for key in ("provider", "model", "fallback_models", "api_key")}


def save_provider_config(
    db: Session, *, provider: str, model: str, fallback_models: list[str], api_key: str,
) -> dict:
    current = get_provider_config(db)
    key = api_key.strip() or (current["api_key"] if current["provider"] == provider else "")
    if not key:
        raise ValueError("Paste an API key to connect this provider.")
    encrypted = encrypt_api_key(key)
    row = db.query(AIProviderConfig).filter(AIProviderConfig.id == 1).first()
    data = {
        "provider": provider,
        "model": model,
        "fallback_models": json.dumps(fallback_models),
        "encrypted_api_key": encrypted,
    }
    if row:
        for field, value in data.items():
            setattr(row, field, value)
    else:
        db.add(AIProviderConfig(id=1, **data))
    db.commit()
    return get_provider_config(db)


def clear_provider_config(db: Session) -> None:
    db.query(AIProviderConfig).filter(AIProviderConfig.id == 1).delete()
    db.query(StoreSetting).filter(StoreSetting.key == SETTING_KEY).delete()
    db.commit()


# Compatibility for existing provider settings routes and any integrations using
# the previous Gemini-only config shape.
def read_config(db: Session) -> dict:
    config = get_provider_config(db)
    keys = {config["provider"]: config["api_key"]} if config["api_key"] else {}
    models = {"gemini": config["model"]} if config["provider"] == "gemini" else {}
    return {"models": models, "keys": keys}


def save_config(db: Session, *, model: str, api_key: str, clear_key: bool = False) -> dict:
    if clear_key:
        clear_provider_config(db)
        return read_config(db)
    config = get_provider_config(db)
    save_provider_config(
        db,
        provider="gemini",
        model=model.strip() or DEFAULT_GEMINI_MODEL,
        fallback_models=config["fallback_models"] or DEFAULT_GEMINI_FALLBACKS.copy(),
        api_key=api_key,
    )
    return read_config(db)


def public_config(db: Session) -> dict:
    config = get_provider_config(db)
    return {
        "provider": config["provider"],
        "model": config["model"],
        "configured": config["configured"],
        "key_saved": config["key_saved"],
        "key_source": config["key_source"],
        "fallback_models": config["fallback_models"],
    }
