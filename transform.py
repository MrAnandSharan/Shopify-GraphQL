import uuid
from typing import Any


def transform_to_everstox_payload(order) -> dict[str, Any]:
    """
    Transform a single Shopify order (dict) into an Everstox-compatible JSON payload.
    """

    # Mock placeholder fields
    shop_instance_id = str(uuid.uuid4())
    order_priority = 50  # Default mid-level priority

    # Extract currency and price
    currency = order.get("currency_code", "EUR")
    total_price = float(order.get("total_price", 0.0))

    # Since you don’t have item-level data yet, mock a single item
    order_items = [{
        "quantity": 1,
        "product": {"sku": "UNKNOWN_SKU"},
        "price_set": [{
            "quantity": 1,
            "currency": currency,
            "price_net_after_discount": total_price,
            "tax_amount": 0.0,
            "tax_rate": 0.0,
            "price": total_price,
            "tax": 0.0,
            "discount": 0.0,
            "discount_gross": 0.0
        }],
        "custom_attributes": []
    }]

    # Mock address (Shopify gives it in shippingAddress normally)
    shipping_address = {
        "first_name": "Unknown",
        "last_name": "Customer",
        "country_code": "DE",
        "city": "Berlin",
        "zip": "10115",
        "address_1": "Mock Street 123",
        "address_type": "private"
    }

    # Shipping and tax mapping
    shipping_price = {
        "currency": currency,
        "price_net_after_discount": total_price,
        "tax_amount": 0.0,
        "tax_rate": 0.0,
        "price": total_price,
        "tax": 0.0,
        "discount": 0.0,
        "discount_gross": 0.0
    }

    everstox_payload = {
        "shop_instance_id": shop_instance_id,
        "order_number": order["name"],
        "order_date": order["created_at"],
        "customer_email": order.get("email", "unknown@example.com"),
        "financial_status": order.get("financial_status", "PAID"),
        "order_priority": order_priority,
        "shipping_address": shipping_address,
        "billing_address": shipping_address,
        "shipping_price": shipping_price,
        "custom_attributes": [],
        "order_items": order_items,
        "attachments": []
    }

    return everstox_payload
