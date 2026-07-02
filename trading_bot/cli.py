#!/usr/bin/env python3
"""
cli.py
------
Command-line entry point for the Binance Futures Testnet trading bot.

Usage examples:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

    python cli.py --symbol BTCUSDT --side SELL --type LIMIT \\
        --quantity 0.01 --price 65000

    python cli.py --symbol BTCUSDT --side BUY --type STOP-LIMIT \\
        --quantity 0.01 --price 64000 --stop-price 64500

Credentials are read from environment variables:
    BINANCE_TESTNET_API_KEY
    BINANCE_TESTNET_API_SECRET
"""

import argparse
import os
import sys
from dotenv import load_dotenv

load_dotenv()

from bot.client import BinanceFuturesTestnetClient
from bot.logging_config import setup_logging
from bot.orders import OrderError, place_order, format_order_summary, format_order_response
from bot.validators import validate_order_input


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Place MARKET / LIMIT / STOP-LIMIT orders on Binance Futures Testnet.",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"],
                         help="Order side: BUY or SELL")
    parser.add_argument("--type", required=True, dest="order_type",
                         choices=["MARKET", "LIMIT", "STOP-LIMIT", "market", "limit", "stop-limit"],
                         help="Order type: MARKET, LIMIT, or STOP-LIMIT (bonus)")
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", type=float, default=None,
                         help="Limit price (required for LIMIT and STOP-LIMIT orders)")
    parser.add_argument("--stop-price", type=float, default=None, dest="stop_price",
                         help="Stop trigger price (required for STOP-LIMIT orders)")
    parser.add_argument("--log-level", default="INFO",
                         choices=["DEBUG", "INFO", "WARNING", "ERROR"],
                         help="Console log verbosity (default: INFO)")
    return parser


def main():
    parser = build_arg_parser()
    args = parser.parse_args()

    logger = setup_logging(args.log_level)

    # ---- 1. Validate input -------------------------------------------------
    try:
        order = validate_order_input(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValueError as exc:
        logger.error("Input validation failed: %s", exc)
        print(f"\n[INVALID INPUT] {exc}\n")
        sys.exit(1)

    # Show the user exactly what will be submitted, before we submit it.
    print("\n" + format_order_summary(order) + "\n")

    # ---- 2. Build the Binance client ---------------------------------------
    api_key = os.environ.get("BINANCE_TESTNET_API_KEY")
    api_secret = os.environ.get("BINANCE_TESTNET_API_SECRET")

    try:
        binance_client = BinanceFuturesTestnetClient(api_key, api_secret)
    except ValueError as exc:
        logger.error("Client initialization failed: %s", exc)
        print(f"\n[CONFIG ERROR] {exc}\n")
        sys.exit(1)

    # ---- 3. Place the order -------------------------------------------------
    try:
        response = place_order(binance_client, order)
    except OrderError as exc:
        logger.error("Order placement failed: %s", exc)
        print(f"\n[ORDER FAILED] {exc}\n")
        sys.exit(1)
    except Exception as exc:  # network failures, unexpected errors
        logger.exception("Unexpected error while placing order")
        print(f"\n[UNEXPECTED ERROR] {exc}\n")
        sys.exit(1)

    # ---- 4. Print a clean success summary -----------------------------------
    print(format_order_response(response) + "\n")
    print("[SUCCESS] Order placed successfully.\n")


if __name__ == "__main__":
    main()
