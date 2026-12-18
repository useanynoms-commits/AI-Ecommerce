"""Encrypt provider credentials at rest using the app's required secret key."""
import base64
import hashlib
import os

from cryptography.fernet import Fernet, InvalidToken


def _fernet():
    secret = os.getenv("AI_CONFIG_ENCRYPTION_KEY") or os.getenv("SECRET_KEY")
    if not secret:
        raise RuntimeError("Set AI_CONFIG_ENCRYPTION_KEY (or SECRET_KEY) before saving AI credentials.")
    derived = hashlib.sha256((secret + ":ecom-minutes-ai-provider:v1").encode()).digest()
    return Fernet(base64.urlsafe_b64encode(derived))


def encrypt_api_key(value: str) -> str:
    return _fernet().encrypt(value.encode()).decode()


def decrypt_api_key(value: str) -> str:
    try:
        return _fernet().decrypt(value.encode()).decode()
    except InvalidToken as exc:
        raise RuntimeError("Unable to decrypt the saved AI key. Check the encryption key configuration.") from exc
