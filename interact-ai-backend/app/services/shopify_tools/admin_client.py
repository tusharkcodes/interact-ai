
import httpx
import logging

logger = logging.getLogger(__name__)

import httpx
import logging

logger = logging.getLogger(__name__)


class ShopifyStorefrontClient:

    def __init__(
        self,
        shop: str,
        access_token: str
    ):
        if not shop or not access_token:
            raise ValueError("Shop and access token are required")

        self.url = (
            f"https://{shop}/api/2026-10/graphql.json"
        )

        self.headers = {
            "Content-Type": "application/json",
            "X-Shopify-Storefront-Access-Token": access_token
        }

    async def graphql(
        self,
        query: str,
        variables: dict = None
    ):
        try:
            async with httpx.AsyncClient(timeout=30) as client:

                response = await client.post(
                    self.url,
                    headers=self.headers,
                    json={
                        "query": query,
                        "variables": variables or {}
                    }
                )

                response.raise_for_status()

                result = response.json()

                # Handle top-level GraphQL errors
                if result.get("errors"):
                    raise RuntimeError(
                        f"Shopify GraphQL errors: {result['errors']}"
                    )

                return result.get("data")

        except httpx.HTTPStatusError:
            logger.exception(
                "Shopify Storefront HTTP request failed"
            )
            raise

        except Exception:
            logger.exception(
                "Shopify Storefront API request failed"
            )
            raise

class ShopifyAdminClient:

    def __init__(self, shop: str, access_token: str):
        if not shop or not access_token:
            raise ValueError("Shop and access token are required")

        self.url = (
            f"https://{shop}/admin/api/2026-10/graphql.json"
        )

        self.headers = {
            "Content-Type": "application/json",
            "X-Shopify-Access-Token": access_token
        }

    async def graphql(self, query: str, variables: dict = None):

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:

                response = await client.post(
                    self.url,
                    headers=self.headers,
                    json={
                        "query": query,
                        "variables": variables or {}
                    }
                )

                response.raise_for_status()

                result = response.json()

                # Shopify GraphQL-level errors
                if result.get("errors"):
                    logger.error(
                        "Shopify GraphQL errors: %s",
                        result["errors"]
                    )

                    raise RuntimeError(
                        "Shopify returned GraphQL errors"
                    )

                return result.get("data")

        except httpx.TimeoutException:
            logger.exception("Shopify API request timed out")
            raise RuntimeError("Shopify API request timed out")

        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Shopify HTTP error: {exc.response.status_code}"
            )

        except httpx.RequestError:
            logger.exception("Shopify connection failed")
            raise RuntimeError("Unable to connect to Shopify")

        except ValueError:
            logger.exception("Invalid JSON response from Shopify")
            raise RuntimeError("Invalid response received from Shopify")

        except Exception:
            logger.exception("Unexpected Shopify API error")
            raise
