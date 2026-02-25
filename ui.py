import streamlit as st

from bot.client import get_client
from bot.orders import place_order, wait_until_filled
from bot.validators import (
    validate_side,
    validate_order_type,
    validate_quantity,
)

st.set_page_config(page_title="Binance Futures Bot", layout="centered")

st.title("🚀 Binance Futures Testnet Trading Bot")

st.markdown("Place MARKET or LIMIT orders easily.")

# ==========================
# INPUTS
# ==========================

symbol = st.text_input("Symbol", value="BTCUSDT")

side = st.selectbox("Side", ["BUY", "SELL"])

order_type = st.selectbox("Order Type", ["MARKET", "LIMIT"])

quantity = st.number_input("Quantity", min_value=0.0001, value=0.002)

price = None
if order_type == "LIMIT":
    price = st.number_input("Price", min_value=1.0, value=65000.0)

# ==========================
# PLACE ORDER BUTTON
# ==========================

if st.button("Place Order"):

    try:
        # validations
        validate_side(side)
        validate_order_type(order_type)
        validate_quantity(quantity)

        if order_type == "LIMIT" and not price:
            st.error("Price required for LIMIT order")
            st.stop()

        client = get_client()

        st.info("Submitting order...")

        # place order
        response = place_order(
            client,
            symbol,
            side,
            order_type,
            quantity,
            price,
        )

        st.success("Order submitted!")

        st.write("### Order Submitted")
        st.json(response)

        # wait for execution
        st.info("Waiting for execution...")

        final_order = wait_until_filled(
            client,
            symbol,
            response["orderId"],
            timeout=30
        )

        st.success("Order Executed Successfully!")

        st.write("### Final Order Status")
        st.write(f"Order ID: {final_order['orderId']}")
        st.write(f"Status: {final_order['status']}")
        st.write(f"Executed Qty: {final_order['executedQty']}")
        st.write(f"Avg Price: {final_order['avgPrice']}")

    except Exception as e:
        st.error(f"Error: {e}")