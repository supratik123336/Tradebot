import time
from bot.logging_config import setup_logger

logger = setup_logger()


def place_order(client, symbol, side, order_type, quantity, price=None):
    """
    Place MARKET or LIMIT order with proper logging.
    """

    try:
        logger.info(
            f"ORDER_REQUEST symbol={symbol} side={side} "
            f"type={order_type} qty={quantity} price={price}"
        )

        if order_type == "MARKET":

            response = client.futures_create_order(
                symbol=symbol,
                side=side,
                type=order_type,
                quantity=quantity,
            )

        elif order_type == "LIMIT":

            response = client.futures_create_order(
                symbol=symbol,
                side=side,
                type=order_type,
                quantity=quantity,
                price=price,
                timeInForce="GTC",
            )

        logger.info(f"ORDER_RESPONSE {response}")

        return response

    except Exception as e:
        logger.exception("ORDER_FAILED")
        raise RuntimeError(f"Failed to place order: {e}")


def wait_until_filled(client, symbol, order_id, timeout=30):
    """
    Wait until order is FILLED.
    """

    start_time = time.time()

    logger.info(f"WAITING_FOR_FILL order_id={order_id}")

    while True:

        try:
            order = client.futures_get_order(
                symbol=symbol,
                orderId=order_id,
            )

            status = order["status"]

            logger.info(f"ORDER_STATUS {order_id} -> {status}")

            if status == "FILLED":
                logger.info(f"ORDER_FILLED {order_id}")
                return order

            if time.time() - start_time > timeout:
                logger.warning(f"ORDER_TIMEOUT {order_id}")
                raise TimeoutError("Order not filled within timeout")

            time.sleep(2)

        except Exception:
            logger.exception("ORDER_STATUS_CHECK_FAILED")
            raise