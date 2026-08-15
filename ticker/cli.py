"""Command-line interface for the ticker package."""

import argparse
import getpass
import json
import sys
from pathlib import Path

from ticker.config import load_config, validate_config
from ticker.output import format_error, format_result
from ticker.secrets import get_secret, import_from_env_file, store_secret


def cmd_run(args: argparse.Namespace) -> None:
    """Run market analysis."""
    # Lazy imports to avoid failing before setup
    from ticker.indicators.engine import compute_indicators
    from ticker.providers.twelvedata import TwelveDataProvider

    config_path = Path(args.config)
    config = load_config(config_path)

    api_key = get_secret("TWELVEDATA_API_KEY")
    if not api_key:
        print(
            format_error(
                "missing_credentials",
                "TWELVEDATA_API_KEY is not set. "
                "Run 'ticker setup-secrets'.",
            ),
            file=sys.stderr,
        )
        sys.exit(1)

    provider = TwelveDataProvider(api_key=api_key)
    df = provider.get_ohlcv(
        symbol=config.symbol,
        interval=config.timeframe,
        limit=config.limit,
    )

    if df.empty:
        print(
            format_error(
                "no_data",
                f"No data returned for {config.symbol}.",
            ),
            file=sys.stderr,
        )
        sys.exit(1)

    # Convert Pydantic indicators config to plain dict
    ind_dict = {}
    for field_name in config.indicators.model_fields:
        field_val = getattr(config.indicators, field_name)
        if field_val is not None:
            ind_dict[field_name] = field_val.model_dump()

    indicators_result = compute_indicators(
        df, ind_dict, output_mode=config.output_mode
    )

    if config.output_mode == "latest":
        output_data = {
            "timestamp": str(df.index[-1]),
            "latest_price": float(df["close"].iloc[-1]),
        }
    else:
        output_data = []
        for idx, row in df.iterrows():
            output_data.append({
                "timestamp": str(idx),
                "open": float(row["open"]),
                "high": float(row["high"]),
                "low": float(row["low"]),
                "close": float(row["close"]),
                "volume": float(row["volume"]),
            })

    print(format_result(
        symbol=config.symbol,
        exchange=config.exchange,
        timeframe=config.timeframe,
        data=output_data,
        indicators=indicators_result,
        provider="TWELVEDATA"
    ))


def cmd_setup_secrets(args: argparse.Namespace) -> None:
    """Setup secrets in the keyring."""
    if args.from_env:
        env_path = Path(args.from_env)
        if not env_path.is_file():
            print(
                format_error("file_not_found", f"Environment file not found: {env_path}"),
                file=sys.stderr
            )
            sys.exit(1)
        stored = import_from_env_file(env_path)
        print(json.dumps({"status": "success", "imported_keys": list(stored.keys())}))
    else:
        api_key = getpass.getpass("Enter TWELVEDATA_API_KEY: ")
        store_secret("TWELVEDATA_API_KEY", api_key)
        print(json.dumps({"status": "success", "message": "Secret stored in keyring."}))


def cmd_validate(args: argparse.Namespace) -> None:
    """Validate a configuration file."""
    config_path = Path(args.config)
    errors = validate_config(config_path)
    if errors:
        print(json.dumps({"status": "invalid", "errors": errors}, indent=2))
        sys.exit(1)
    else:
        print(json.dumps({"status": "valid", "file": str(config_path)}, indent=2))


def main() -> None:
    """Main entrypoint for the CLI."""
    parser = argparse.ArgumentParser(description="LLM-driven market analysis CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Run command
    run_parser = subparsers.add_parser("run", help="Run market analysis")
    run_parser.add_argument(
        "--config", default="ticker.yaml", help="Path to config file (default: ticker.yaml)"
    )

    # Setup secrets command
    setup_parser = subparsers.add_parser("setup-secrets", help="Setup API secrets")
    setup_parser.add_argument(
        "--from-env", help="Path to .env file to import secrets from"
    )

    # Validate command
    validate_parser = subparsers.add_parser("validate", help="Validate config file")
    validate_parser.add_argument(
        "--config", default="ticker.yaml", help="Path to config file (default: ticker.yaml)"
    )

    try:
        args = parser.parse_args()
        if args.command == "run":
            cmd_run(args)
        elif args.command == "setup-secrets":
            cmd_setup_secrets(args)
        elif args.command == "validate":
            cmd_validate(args)
    except Exception as e:
        print(format_error("internal_error", str(e)), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
