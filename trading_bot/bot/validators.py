"""
validators.py
--------------
Validation helpers for user-supplied CLI input.

Each function raises a ValueError with a clear, user-friendly message
when the input is invalid, so the CLI layer can catch it and print a
clean error instead of crashing.
"""

import re

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP-LIMIT"}

# Basic pattern: 2-15 uppercase letters/numbers, e.g. BTCUSDT, ETHUSDT
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,15}$")


def validate_symbol(symbol: str) -> str:
    """Validate and normalize a trading pair symbol, e.g. 'btcusdt' -> 'BTCUSDT'."""
    if not symbol or not isinstance(symbol, str):
        raise ValueError("Symbol is required (e.g. BTCUSDT).")

    symbol = symbol.strip().upper()

    if not SYMBOL_PATTERN.match(symbol):
        raise ValueError(
            f"Invalid symbol '{symbol}'. Expected a format like 'BTCUSDT' "
            "(5-15 uppercase letters/numbers, no spaces or symbols)."
        )
    return symbol


def validate_side(side: str) -> str:
    """Validate order side: BUY or SELL."""
    if not side or not isinstance(side, str):
        raise ValueError("Side is required (BUY or SELL).")

    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(f"Invalid side '{side}'. Must be one of {sorted(VALID_SIDES)}.")
    return side


def validate_order_type(order_type: str) -> str:
    """Validate order type: MARKET, LIMIT, or STOP-LIMIT (bonus)."""
    if not order_type or not isinstance(order_type, str):
        raise ValueError("Order type is required (MARKET, LIMIT, or STOP-LIMIT).")

    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. Must be one of {sorted(VALID_ORDER_TYPES)}."
        )
    return order_type


def validate_quantity(quantity) -> float:
    """Validate that quantity is a positive number."""
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a number, got '{quantity}'.")

    if quantity <= 0:
        raise ValueError(f"Quantity must be greater than 0, got {quantity}.")
    return quantity


def validate_price(price, order_type: str):
    """
    Validate price. Required (and must be positive) for LIMIT and STOP-LIMIT
    orders. Ignored for MARKET orders.
    """
    if order_type == "MARKET":
        return None

    if price is None:
        raise ValueError(f"Price is required for {order_type} orders.")

    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price must be a number, got '{price}'.")

    if price <= 0:
        raise ValueError(f"Price must be greater than 0, got {price}.")
    return price


def validate_stop_price(stop_price, order_type: str):
    """Validate stop price. Required (and positive) only for STOP-LIMIT orders."""
    if order_type != "STOP-LIMIT":
        return None

    if stop_price is None:
        raise ValueError("Stop price is required for STOP-LIMIT orders.")

    try:
        stop_price = float(stop_price)
    except (TypeError, ValueError):
        raise ValueError(f"Stop price must be a number, got '{stop_price}'.")

    if stop_price <= 0:
        raise ValueError(f"Stop price must be greater than 0, got {stop_price}.")
    return stop_price


def validate_order_input(symbol, side, order_type, quantity, price=None, stop_price=None):
    """
    Run all validations together and return a clean, normalized dict.
    Raises ValueError on the first invalid field encountered.
    """
    order_type = validate_order_type(order_type)
    clean = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": order_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, order_type),
        "stop_price": validate_stop_price(stop_price, order_type),
    }
    return clean
