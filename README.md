# python-market-ticker

LLM-driven market analysis CLI — fetch OHLCV data and compute technical indicators via a declarative YAML configuration file.

## Features
- Declarative configuration using YAML
- Fetch market data directly via API integration
- Compute various technical indicators
- Structured JSON output intended for LLMs
- Secure API key management using the OS keyring

## Installation

Using `poetry`:
```bash
poetry install
```

Using `pip`:
```bash
pip install .
```

## Quick Start
1. **Setup Secrets**
   ```bash
   ticker setup-secrets
   # Follow prompts to insert your TWELVEDATA_API_KEY
   # Or use from env: ticker setup-secrets --from-env .env
   ```
2. **Create `ticker.yaml`**
   ```yaml
   symbol: BTC/USD
   exchange: TWELVEDATA
   timeframe: 1h
   limit: 500
   ```
3. **Run Analysis**
   ```bash
   ticker run --config ticker.yaml
   ```

## Configuration Reference

| Field | Type | Description |
|-------|------|-------------|
| `symbol` | string | Trading pair (e.g., BTC/USD) |
| `exchange` | string | Exchange to fetch data from |
| `timeframe` | string | Data timeframe (e.g., 1h, 1day) |
| `limit` | integer | Number of OHLCV bars (1-5000) |
| `indicators` | object | Indicator configuration mapping |

## CLI Commands
- `ticker run --config <file.yaml>`: Run data fetch and indicators computation
- `ticker validate --config <file.yaml>`: Validate a configuration file
- `ticker setup-secrets`: Interactive secret manager

## Indicators

| Indicator | Configuration | Description |
|-----------|---------------|-------------|
| RSI | `period: <int>` | Relative Strength Index |
| SMA | `periods: [<int>, ...]` | Simple Moving Average |
| EMA | `periods: [<int>, ...]` | Exponential Moving Average |
| MACD | `fast: <int>`, `slow: <int>`, `signal: <int>` | Moving Average Convergence Divergence |
| Bollinger Bands | `period: <int>`, `std_dev: <float>` | Bollinger Bands |

## API Key Setup
1. Register at [Twelve Data](https://twelvedata.com/register).
2. Generate an API key.
3. Add it via `ticker setup-secrets`.

## Security Model
`python-market-ticker` uses your OS's native `keyring` service to securely store API keys. This means keys are never exposed in plaintext configurations or environment variables outside the keyring process, providing a robust security model, especially when interacting with LLMs.

## Development
```bash
poetry install
pytest
ruff check .
```

## License
MIT
