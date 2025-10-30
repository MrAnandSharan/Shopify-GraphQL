import graphene
from client import GraphQLClient
from main import logger


class OrderType(graphene.ObjectType):
    id = graphene.String()
    name = graphene.String()
    email = graphene.String()
    created_at = graphene.String()
    total_price = graphene.String()
    currency_code = graphene.String()
    financial_status = graphene.String()
    fulfillment_status = graphene.String()


class GetLatestOrders(graphene.ObjectType):
    latest_orders = graphene.List(
        OrderType,
        description="Fetch the 14 most recent Shopify orders that are paid and not fully fulfilled"
    )

    def resolve_latest_orders(root, info) -> list[OrderType]:
        """
        Fetch the latest 14 paid but unfulfilled Shopify orders sorted by createdAt (descending).
        """
        try:
            client = GraphQLClient()

            query = """
            query getLatestOrders(
              $first: Int!,
              $sortKey: OrderSortKeys,
              $reverse: Boolean!,
              $query: String
            ) {
              orders(first: $first, sortKey: $sortKey, reverse: $reverse, query: $query) {
                edges {
                  node {
                    id
                    name
                    email
                    createdAt
                    financialStatus
                    fulfillmentStatus
                    totalPriceSet {
                      shopMoney {
                        amount
                        currencyCode
                      }
                    }
                  }
                }
              }
            }
            """

            variables = {
                "first": 14,
                "sortKey": "CREATED_AT",
                "reverse": True,
                "query": "financial_status:paid fulfillment_status:unfulfilled"
            }

            data = client.execute(query, variables)
            client.client.close()

            orders = data.get("orders", {}).get("edges", [])

            return [
                OrderType(
                    id=o["node"]["id"],
                    name=o["node"]["name"],
                    email=o["node"].get("email"),
                    created_at=o["node"]["createdAt"],
                    total_price=o["node"]["totalPriceSet"]["shopMoney"]["amount"],
                    currency_code=o["node"]["totalPriceSet"]["shopMoney"]["currencyCode"],
                    financial_status=o["node"]["financialStatus"],
                    fulfillment_status=o["node"]["fulfillmentStatus"],
                )
                for o in orders
            ]
        except Exception as e:
            logger.error(f"Error: {e}")
            raise Exception(f"Error: {e}")