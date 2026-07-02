"""
client.py
---------
Thin wrapper around the python-binance Client, configured to point at the
Binance Futures Testnet (USDT-M).

Keeping all Binance-specific setup here means the rest of the app (orders.py,
cli.py) never has to know about API keys, base URLs, or the underlying SDK.
"""

import logging

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException

logger = logging.getLogger("trading_bot.client")

# Binance Futures Testnet base URL (USDT-M)
FUTURES_TESTNET_URL = "https://testnet.binancefuture.com"


class BinanceFuturesTestnetClient:
    """
    Wraps python-binance's Client and points all futures endpoints at the
    Binance Futures Testnet instead of production.
    """

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError(
                "API key and secret are required. Set BINANCE_TESTNET_API_KEY "
                "and BINANCE_TESTNET_API_SECRET environment variables."
            )

        # `ping=False` skips python-binance's automatic connectivity check
        # against production Binance on construction - we only ever want to
        # talk to the futures testnet, which we configure explicitly below.
        self.client = Client(api_key, api_secret, ping=False)
        # Redirect the futures endpoints to the testnet base URL.
        self.client.FUTURES_URL = FUTURES_TESTNET_URL + "/fapi"
        logger.debug("Initialized Binance Futures Testnet client (base_url=%s)", FUTURES_TESTNET_URL)

    def ping(self):
        """Simple connectivity check against the futures testnet."""
        logger.info("Pinging Binance Futures Testnet...")
        try:
            result = self.client.futures_ping()
            logger.info("Ping successful.")
            return result
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Ping failed: %s", exc)
            raise

    def get_account_balance(self):
        """Fetch futures account balance (useful for sanity checks)."""
        logger.info("Fetching futures account balance...")
        try:
            balance = self.client.futures_account_balance()
            logger.debug("Balance response: %s", balance)
            return balance
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Failed to fetch balance: %s", exc)
            raise

    def create_order(self, **params):
        """
        Pass-through to the underlying futures_create_order call.
        All request params and the raw response/errors are logged here,
        since every order (regardless of type) flows through this method.
        """
        logger.info("Placing order | request params: %s", params)
        try:
            response = self.client.futures_create_order(**params)
            logger.info("Order placed successfully | response: %s", response)
            return response
        except BinanceAPIException as exc:
            # Raised by Binance itself (e.g. invalid symbol, insufficient balance)
            logger.error(
                "Binance API error while placing order | code=%s message=%s",
                exc.code, exc.message,
            )
            raise
        except BinanceRequestException as exc:
            # Raised for malformed requests / connectivity issues before Binance responds
            logger.error("Binance request error while placing order: %s", exc)
            raise
