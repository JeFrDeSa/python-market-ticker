"""Tests for the CLI module."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from ticker.cli import main


def test_validate_valid_config(
    tmp_path, monkeypatch, capsys
):
    """Test validate command with a valid config file."""
    config_file = tmp_path / "ticker.yaml"
    config_file.write_text(
        "symbol: BTC/USD\n"
        "exchange: TWELVEDATA\n"
        "timeframe: 1h\n"
        "limit: 500\n"
    )
    monkeypatch.setattr(
        sys,
        "argv",
        ["ticker", "validate", "--config", str(config_file)],
    )
    main()
    captured = capsys.readouterr()
    output = json.loads(captured.out)
    assert output["status"] == "valid"


def test_validate_invalid_config(
    tmp_path, monkeypatch, capsys
):
    """Test validate command with an invalid config."""
    config_file = tmp_path / "ticker.yaml"
    config_file.write_text(
        "symbol: BTC/USD\ntimeframe: 2d\n"
    )
    monkeypatch.setattr(
        sys,
        "argv",
        ["ticker", "validate", "--config", str(config_file)],
    )
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    output = json.loads(captured.out)
    assert output["status"] == "invalid"
    assert len(output["errors"]) > 0


@patch("ticker.cli.get_secret")
def test_run_missing_credentials(
    mock_get_secret, tmp_path, monkeypatch, capsys
):
    """Test run command when API key is missing."""
    mock_get_secret.return_value = None
    config_file = tmp_path / "ticker.yaml"
    config_file.write_text(
        "symbol: BTC/USD\n"
        "exchange: TWELVEDATA\n"
        "timeframe: 1h\n"
        "limit: 500\n"
    )
    monkeypatch.setattr(
        sys,
        "argv",
        ["ticker", "run", "--config", str(config_file)],
    )
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    output = json.loads(captured.err)
    assert output["error"] == "missing_credentials"


def test_help_command(monkeypatch):
    """Test --help flag exits cleanly."""
    monkeypatch.setattr(
        sys, "argv", ["ticker", "--help"]
    )
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 0
