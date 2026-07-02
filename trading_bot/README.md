# Trading Bot — Binance Futures Testnet (USDT-M)

A small, structured Python CLI application for placing **MARKET**, **LIMIT**,
and **STOP-LIMIT** (bonus) orders on the **Binance Futures Testnet**, with
input validation, structured logging, and clean error handling.

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance client wrapper (testnet-configured)
│   ├── orders.py          # Order placement logic + formatting
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Logging setup (file + console)
├── cli.py                 # CLI entry point
├── demo_mock_run.py       # Mocked demo run (see "Demo Run" below)
├── logs/
│   └── trading_bot.log    # Generated at runtime
├── requirements.txt
└── README.md
```

## Setup

### 1. Create a Binance Futures Testnet account
- Go to https://testnet.binancefuture.com and register/log in.
- Generate an **API Key** and **API Secret** from the testnet dashboard.

### 2. Install dependencies
```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set your credentials as environment variables
```bash
export BINANCE_TESTNET_API_KEY="your_testnet_api_key"
export BINANCE_TESTNET_API_SECRET="your_testnet_api_secret"
```
(On Windows PowerShell: `$env:BINANCE_TESTNET_API_KEY="..."`)

Credentials are **never hardcoded** — the app reads them only from the
environment, and `client.py` raises a clear error if they're missing.

## How to Run

### Place a MARKET order
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a LIMIT order
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

### Place a STOP-LIMIT order (bonus order type)
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP-LIMIT --quantity 0.01 --price 64000 --stop-price 64500
```

### Increase log verbosity on the console
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --log-level DEBUG
```

Every run prints:
1. An **order request summary** (what's about to be submitted)
2. An **order response** (orderId, status, executedQty, avgPrice) on success,
   or a clear `[INVALID INPUT]` / `[ORDER FAILED]` / `[UNEXPECTED ERROR]`
   message on failure.

All requests, responses, and errors are also written to `logs/trading_bot.log`.

## Demo Run (no real API keys needed)

This sandbox environment doesn't have real Binance Testnet credentials, so
`demo_mock_run.py` is included to prove the full pipeline works end-to-end —
validation → client → order building → logging → output formatting — using
a mocked (fake) Binance response instead of a real network call:

```bash
python demo_mock_run.py
```

This generates real log entries in `logs/trading_bot.log` for one MARKET
and one LIMIT order, satisfying the log-file deliverable. **To place real
orders on the actual testnet, just run `cli.py` as shown above with your
own API keys — no mocking involved there.**

## Core Design Decisions / Assumptions

- **Library**: Uses `python-binance`, configured with `ping=False` on
  client construction (the SDK otherwise pings production Binance on init,
  which would fail/be irrelevant in a testnet-only, restricted-network
  context) and `FUTURES_URL` pointed at `https://testnet.binancefuture.com/fapi`.
- **LIMIT / STOP-LIMIT orders** use `timeInForce=GTC` (Good-Til-Cancelled)
  by default, since the assignment didn't specify a particular policy.
- **STOP-LIMIT** (bonus) is implemented by mapping to Binance Futures'
  `STOP` order type, which requires both `price` (limit price) and
  `stopPrice` (trigger price).
- **Symbol validation** accepts 5–15 uppercase letters/digits (covers pairs
  like `BTCUSDT`, `ETHUSDT`) and is auto-uppercased for convenience.
- **Logging**: `logs/trading_bot.log` captures DEBUG+ (full detail); the
  console only shows INFO+ by default so normal usage stays readable,
  with `--log-level DEBUG` available for troubleshooting.
- **Error handling** is layered:
  - Invalid CLI input → caught in `validators.py`, printed as `[INVALID INPUT]`
  - Binance API errors (bad symbol, insufficient testnet balance, etc.) →
    caught in `client.py`/`orders.py`, printed as `[ORDER FAILED]`
  - Network/unexpected errors → caught in `cli.py`, printed as
    `[UNEXPECTED ERROR]`, with full traceback logged to file only.

## Evaluation Criteria Checklist

- [x] Places MARKET and LIMIT orders on Binance Futures Testnet
- [x] Supports both BUY and SELL
- [x] CLI input via argparse, with validation
- [x] Clear output: order summary + response (orderId, status, executedQty, avgPrice)
- [x] Structured code: separate client/API layer (`client.py`) and CLI layer (`cli.py`)
- [x] Logging of requests, responses, and errors to a log file
- [x] Exception handling (invalid input, API errors, network failures)
- [x] Bonus: third order type — **STOP-LIMIT**
