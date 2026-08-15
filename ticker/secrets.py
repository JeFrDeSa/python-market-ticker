"""Secrets management via OS keyring."""

from pathlib import Path

import keyring
from dotenv import dotenv_values

SERVICE_NAME = "ticker"

ALLOWED_KEYS = {
    "twelvedata": ["TWELVEDATA_API_KEY"]
}


def validate_key(key: str) -> bool:
    """Check if a key is in the allowed keys list."""
    for keys in ALLOWED_KEYS.values():
        if key in keys:
            return True
    return False


def store_secret(key: str, value: str) -> None:
    """Store a secret in the keyring."""
    keyring.set_password(SERVICE_NAME, key, value)


def get_secret(key: str) -> str | None:
    """Retrieve a secret from the keyring."""
    return keyring.get_password(SERVICE_NAME, key)


def delete_secret(key: str) -> None:
    """Delete a secret from the keyring."""
    try:
        keyring.delete_password(SERVICE_NAME, key)
    except keyring.errors.PasswordDeleteError:
        pass


def import_from_env_file(path: Path) -> dict[str, str]:
    """Import allowed secrets from a .env file."""
    values = dotenv_values(path)
    stored = {}
    for k, v in values.items():
        if k and v and validate_key(k):
            store_secret(k, v)
            stored[k] = v
    return stored


def get_provider_credentials(provider: str) -> dict[str, str | None]:
    """Get all credentials for a given provider."""
    credentials = {}
    keys = ALLOWED_KEYS.get(provider, [])
    for key in keys:
        credentials[key] = get_secret(key)
    return credentials
