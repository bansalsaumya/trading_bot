"""
orders.py
---------
Order placement logic. Builds the correct request parameters for each
supported order type and delegates the actual API call to the client
layer (client.py). Also formats a clean summary of the response for
the CLI to print.
"""

import logging

logger = logging.getLogger("trading_bot.orders")


class OrderError(Exception):
    """Raised when an order cannot be placed, wrapping the underlying cause."""


def _build_order_params(order: dict) -> dict:
    """
    Translate our normalized/validated order dict into the parameter
    format expected by Binance's futures_create_order endpoint.
    """
    symbol = order["symbol"]
    side = order["side"]
    order_type = order["order_type"]
    quantity = order["quantity"]

    params = {
        "symbol": symbol,
        "side": side,
        "quantity": quantity,
    }

    if order_type == "MARKET":
        params["type"] = "MARKET"

    elif order_type == "LIMIT":
        params.update({
            "type": "LIMIT",
            "timeInForce": "GTC",  # Good-Til-Cancelled
            "price": order["price"],
        })

    elif order_type == "STOP-LIMIT":
        # Binance Futures calls this order type "STOP"
        params.update({
            "type": "STOP",
            "timeInForce": "GTC",
            "price": order["price"],
            "stopPrice": order["stop_price"],
        })

    else:
        raise OrderError(f"Unsupported order type: {order_type}")

    return params


def place_order(binance_client, order: dict) -> dict:
    """
    Place an order using the given client and a validated order dict
    (as produced by validators.validate_order_input).

    Returns the raw Binance response dict on success.
    Raises OrderError on any failure (API error, network error, etc.).
    """
    params = _build_order_params(order)
    logger.debug("Built order params: %s", params)

    try:
        response = binance_client.create_order(**params)
        return response
    except Exception as exc:
        # client.py already logs the detailed error; we wrap it here so the
        # CLI layer has one consistent exception type to catch.
        raise OrderError(str(exc)) from exc


def format_order_summary(order: dict) -> str:
    """Human-readable summary of the order about to be / that was requested."""
    lines = [
        "Order Request Summary",
        "----------------------",
        f"Symbol     : {order['symbol']}",
        f"Side       : {order['side']}",
        f"Type       : {order['order_type']}",
        f"Quantity   : {order['quantity']}",
    ]
    if order.get("price") is not None:
        lines.append(f"Price      : {order['price']}")
    if order.get("stop_price") is not None:
        lines.append(f"Stop Price : {order['stop_price']}")
    return "\n".join(lines)


def format_order_response(response: dict) -> str:
    """Human-readable summary of Binance's order response."""
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "N/A")
    avg_price = response.get("avgPrice", "N/A")

    lines = [
        "Order Response",
        "----------------------",
        f"Order ID     : {order_id}",
        f"Status       : {status}",
        f"Executed Qty : {executed_qty}",
        f"Avg Price    : {avg_price}",
    ]
    return "\n".join(lines)
