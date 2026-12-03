# WhiteBIT API tests

Python and pytest tests for the WhiteBIT Public API. They use live market data from `BTC_USDT` and run without an API key.

## Run locally

Use Python 3.12.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -v -rs
```

The suite covers markets, tickers, order-book depth and recent trades, including invalid requests. It also checks local order-book updates and compares the top 10 levels from REST and WebSocket. The live comparison is skipped if the order book moves too fast to match the snapshots.

## GitHub Actions

Tests run on pushes and pull requests to `main`. To start a run manually, go to **Actions > WhiteBIT API tests > Run workflow**.
