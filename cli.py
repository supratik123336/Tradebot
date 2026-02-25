import argparse

from bot.client import get_client
from bot.orders import place_order, wait_until_filled
from bot.validators import (
    validate_side,
    validate_order_type,
    validate_quantity,
)
from bot.logging_config import setup_logger

logger = setup_logger()


def main():

    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot"
    )

    parser.add_argument("--symbol", required=True)
    parser.add_argument("--side", required=True)
    parser.add_argument("--type", required=True)
    parser.add_argument("--quantity", type=float, required=True)
    parser.add_argument("--price", type=float)

    args = parser.parse_args()

    try:

        # =====================
        # VALIDATION
        # =====================
        validate_side(args.side)
        validate_order_type(args.type)
        validate_quantity(args.quantity)

        if args.type == "LIMIT" and args.price is None:
            raise ValueError("Price required for LIMIT order")

        logger.info("STARTING_ORDER_FLOW")

        client = get_client()

        print("\n===== ORDER REQUEST =====")
        print(vars(args))

        # =====================
        # PLACE ORDER
        # =====================
        response = place_order(
            client,
            args.symbol,
            args.side,
            args.type,
            args.quantity,
            args.price,
        )

        print("\n===== ORDER SUBMITTED =====")
        print(f"Order ID: {response.get('orderId')}")
        print(f"Initial Status: {response.get('status')}")

        # =====================
        # WAIT EXECUTION
        # =====================
        print("\n⏳ Waiting for execution...")

        final_order = wait_until_filled(
            client,
            args.symbol,
            response["orderId"],
            timeout=30
        )

        print("\n===== FINAL ORDER STATUS =====")
        print(f"Status: {final_order['status']}")
        print(f"Executed Qty: {final_order['executedQty']}")
        print(f"Avg Price: {final_order['avgPrice']}")

        print("\n✅ Order executed successfully!")

        logger.info("ORDER_FLOW_COMPLETED")

    except TimeoutError as e:
        logger.warning(str(e))
        print(f"\n⚠️ Timeout: {e}")

    except ValueError as e:
        logger.error(f"VALIDATION_ERROR: {e}")
        print(f"\n❌ Validation Error: {e}")

    except Exception as e:
        logger.exception("UNEXPECTED_ERROR")
        print(f"\n❌ Unexpected Error: {e}")


if __name__ == "__main__":
    main()