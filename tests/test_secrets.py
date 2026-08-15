from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from ticker.secrets import (
    ALLOWED_KEYS,
    SERVICE_NAME,
    delete_secret,
    get_provider_credentials,
    get_secret,
    import_from_env_file,
    store_secret,
    validate_key,
)


@patch("ticker.secrets.keyring.set_password")
def test_store_and_get_secret(mock_set_password):
    store_secret("TWELVEDATA_API_KEY", "test_key")
    mock_set_password.assert_called_once_with(SERVICE_NAME, "TWELVEDATA_API_KEY", "test_key")

@patch("ticker.secrets.keyring.get_password")
def test_get_secret_returns_none(mock_get_password):
    mock_get_password.return_value = None
    assert get_secret("TWELVEDATA_API_KEY") is None

@patch("ticker.secrets.keyring.delete_password")
def test_delete_secret(mock_delete_password):
    delete_secret("TWELVEDATA_API_KEY")
    mock_delete_password.assert_called_once_with(SERVICE_NAME, "TWELVEDATA_API_KEY")

def test_validate_key_valid():
    assert validate_key("TWELVEDATA_API_KEY") is True

def test_validate_key_invalid():
    assert validate_key("RANDOM_KEY") is False

@patch("ticker.secrets.get_secret")
def test_get_provider_credentials(mock_get_secret):
    mock_get_secret.return_value = "my_api_key"
    creds = get_provider_credentials("twelvedata")
    assert "TWELVEDATA_API_KEY" in creds
    assert creds["TWELVEDATA_API_KEY"] == "my_api_key"

@patch("ticker.secrets.store_secret")
def test_import_from_env_file(mock_store_secret, tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("TWELVEDATA_API_KEY=test123\nINVALID_KEY=xxx\n")
    import_from_env_file(env_file)
    mock_store_secret.assert_called_once_with("TWELVEDATA_API_KEY", "test123")
