#!/usr/bin/env python3
"""
demo_mock_run.py
-----------------
Demonstration script that exercises the full order-placement flow
(validation -> client -> orders -> logging) using a MOCKED Binance
response instead of a real network call.

Why this exists:
    The Deliverables section asks for log files showing at least one
    MARKET order and one LIMIT order. Real testnet API keys are
    environment-specific and not available in this sandbox, so this
    script patches BinanceFuturesTestnetClient.create_order to return
    a realistic fake response. Every other layer (validation, param
    building, logging, formatting) runs exactly as it would in
    production.

To run against the REAL Binance Futures Testnet instead, just use
cli.py with your BINANCE_TESTNET_API_KEY / BINANCE_TESTNET_API_SECRET
environment variables set - no mocking involved there.
"""

from unittest.mock import patch

from bot.client import BinanceFuturesTestnetClient
from bot.logging_config import setup_logging
from bot.orders import place_order, format_order_summary, format_order_response
from bot.validators import validate_order_input

logger = setup_logging("INFO")


def fake_binance_response(order_id, status, symbol, side, order_type, qty, price=None):
    """Build a realistic-looking fake Binance futures order response."""
    return {
        "orderId": order_id,
        "symbol": symbol,
        "status": status,
        "side": side,
        "type": order_type,
        "executedQty": qty,
        "avgPrice": price or "0.0",
        "origQty": qty,
    }


def run_demo_order(order_dict, fake_response):
    print("\n" + format_order_summary(order_dict))
    # Patch the underlying python-binance SDK call (not our own wrapper), so
    # client.py's real request/response logging still executes normally -
    # only the actual network call to Binance is replaced with a fake result.
    with patch("binance.client.Client.futures_create_order", return_value=fake_response):
        client = BinanceFuturesTestnetClient(api_key="demo_key", api_secret="demo_secret")
        response = place_order(client, order_dict)
    print(format_order_response(response))
    print("[SUCCESS] (mocked) Order placed successfully.\n")


if __name__ == "__main__":
    print("=" * 60)
    print("DEMO RUN 1: MARKET order (mocked Binance response)")
    print("=" * 60)
    market_order = validate_order_input(
        symbol="BTCUSDT", side="BUY", order_type="MARKET", quantity=0.01
    )
    run_demo_order(
        market_order,
        fake_binance_response(
            order_id=100001, status="FILLED", symbol="BTCUSDT",
            side="BUY", order_type="MARKET", qty="0.01", price="65123.40",
        ),
    )

    print("=" * 60)
    print("DEMO RUN 2: LIMIT order (mocked Binance response)")
    print("=" * 60)
    limit_order = validate_order_input(
        symbol="BTCUSDT", side="SELL", order_type="LIMIT", quantity=0.01, price=66000
    )
    run_demo_order(
        limit_order,
        fake_binance_response(
            order_id=100002, status="NEW", symbol="BTCUSDT",
            side="SELL", order_type="LIMIT", qty="0.00", price="66000.00",
        ),
    )

    print("Demo complete. See logs/trading_bot.log for the full request/response log entries.")
