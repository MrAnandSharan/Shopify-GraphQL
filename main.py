# main.py
import logging
import graphene
from query import GetLatestOrders
from transform import transform_to_everstox_payload

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)

schema = graphene.Schema(query=GetLatestOrders)


def fetch_latest_orders():
    logger.info("Fetching the latest Shopify orders...")

    query_str = """
    {
      latestOrders {
        id
        name
        email
        totalPrice
        currencyCode
        createdAt
      }
    }
    """

    try:
        result = schema.execute(query_str)
        if result.errors:
            logger.error(f"GraphQL execution error: {result.errors}")
            return None
        logger.info("Successfully fetched latest orders.")
        return result.data["latestOrders"]
    except Exception as e:
        logger.exception(f"Error while fetching latest orders: {e}")
        return None


if __name__ == "__main__":
    logger.info("Shopify GraphQL Client Started")
    orders = fetch_latest_orders()
    if orders:
        logger.info(f"Fetched {len(orders)} latest orders:\n")
        for order in orders:
            logger.info(f"{order['name']} | {order['totalPrice']} {order['currencyCode']} | {order['createdAt']}")
            payload = transform_to_everstox_payload(order)
            logger.info(f"Payload: {payload}")
    else:
        logger.warning("No orders found or query failed.")
