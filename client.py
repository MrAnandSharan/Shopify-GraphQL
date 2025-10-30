import os
import time
import httpx
import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
logger = logging.getLogger(__name__)


class GraphQLClient:
    def __init__(self, timeout: int = 20):
        self.store_url = os.getenv("SHOPIFY_STORE_URL")
        self.access_token = os.getenv("SHOPIFY_ACCESS_TOKEN")

        if not self.store_url or not self.access_token:
            raise ValueError("Missing SHOPIFY_STORE_URL or SHOPIFY_ACCESS_TOKEN in .env")

        self.headers = {
            "Content-Type": "application/json",
            "X-Shopify-Access-Token": self.access_token
        }

        self.client = httpx.Client(timeout=timeout, headers=self.headers)

    def execute(self, query: str, variables: dict = None, max_retries: int = 3):
        """
        Executes a GraphQL query or mutation against the Shopify API,
        respecting throttling and cost limits.
        """
        payload = {"query": query, "variables": variables or {}}

        for attempt in range(max_retries):
            try:
                response = self.client.post(self.store_url, json=payload)

                if response.status_code == 429:
                    wait_time = 2 ** attempt
                    logger.warning(f"Throttled by Shopify (HTTP 429). Backing off for {wait_time}s...")
                    time.sleep(wait_time)
                    continue

                response.raise_for_status()
                data = response.json()

                # GraphQL-level errors
                if "errors" in data:
                    raise Exception(f"GraphQL errors: {data['errors']}")

                # Log API cost/throttle info from metadata
                ext = data.get("extensions", {}).get("cost", {})
                if ext:
                    requested = ext.get("requestedQueryCost")
                    actual = ext.get("actualQueryCost")
                    throttle = ext.get("throttleStatus", {})
                    remaining = throttle.get("currentlyAvailable", "?")
                    restore_rate = throttle.get("restoreRate", "?")
                    logger.info(
                        f"Shopify API Cost → Requested: {requested}, Actual: {actual}, "
                        f"Remaining: {remaining}, RestoreRate: {restore_rate}/s"
                    )

                    # If remaining cost is too low, back off a bit
                    if remaining is not None and remaining < 50:
                        backoff = 1.5
                        logger.warning(f"Low API budget ({remaining}). Sleeping {backoff}s")
                        time.sleep(backoff)
                return data.get("data")

            except httpx.RequestError as e:
                logger.error(f"Network error: {e}")
                time.sleep(2 ** attempt)

            except Exception as e:
                logger.error(f"GraphQL execution failed: {e}")
                time.sleep(2 ** attempt)

        raise Exception("Max retry attempts reached due to throttling or errors.")

    def __del__(self):
        """Ensure client is closed when instance is destroyed."""
        self.client.close()
