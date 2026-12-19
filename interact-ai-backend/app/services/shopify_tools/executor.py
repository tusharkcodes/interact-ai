
import logging
import json
from app.core.database import SessionLocal
from app.services.shopify_tokens.storefront_token import get_storefront_access_token
from app.services.shopify_tools.admin_client import ShopifyAdminClient, ShopifyStorefrontClient
logger = logging.getLogger(__name__)

STOREFRONT_TOOLS = {"add_to_cart", "update_cart"}


async def get_store_products(
    shop: str,
    access_token: str,
    search_query: str,
    limit: int = 10
):
    try:
        # 1. Validate input parameters
        if not shop or not access_token:
            raise ValueError("Shop and access token are required")

        if not search_query or not search_query.strip():
            raise ValueError("Search query cannot be empty")

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("Limit must be an integer")

        limit = min(max(limit, 1), 50)

        # 2. Initialize Shopify client
        client = ShopifyAdminClient(
            shop=shop,
            access_token=access_token
        )

        # 3. Shopify GraphQL query
        graphql_query = """
        query SearchProducts($first: Int!, $searchQuery: String!) {
            products(first: $first, query: $searchQuery) {
                nodes {
                    id
                    title
                    description
                    handle
                    vendor
                    productType
                    tags

                    featuredImage {
                        url
                        altText
                    }

                    priceRangeV2 {
                        minVariantPrice {
                            amount
                            currencyCode
                        }
                        maxVariantPrice {
                            amount
                            currencyCode
                        }
                    }

                    variants(first: 50) {
                        nodes {
                            id
                            title
                            sku
                            price
                            compareAtPrice
                            availableForSale
                            selectedOptions {
                                name
                                value
                            }
                        }
                    }
                }
            }
        }
        """

        # 4. Prepare GraphQL variables
        variables = {
            "first": limit,
            "searchQuery": search_query.strip()
        }

        # 5. Execute Shopify request
        result = await client.graphql(
            query=graphql_query,
            variables=variables
        )

        # 6. Validate response structure
        if not isinstance(result, dict):
            raise RuntimeError("Invalid Shopify response")

        products_data = result.get("products")

        if not isinstance(products_data, dict):
            raise RuntimeError("Products data missing in Shopify response")

        products = products_data.get("nodes")

        if not isinstance(products, list):
            raise RuntimeError("Invalid products list returned by Shopify")

        logger.info(
            "Successfully retrieved %d products from Shopify",
            len(products)
        )

        return {
            "success": True,
            "count": len(products),
            "products": products
        }

    except ValueError:
        logger.warning("Invalid get_store_products arguments")
        raise

    except Exception:
        logger.exception("Failed to execute get_store_products")
        raise

async def get_product_details(
    shop: str,
    access_token: str,
    product_id: str
):
    try:
        # 1. Validate input parameters
        if not shop or not access_token:
            raise ValueError("Shop and access token are required")

        if not product_id or not product_id.strip():
            raise ValueError("Product ID cannot be empty")

        if not product_id.startswith("gid://shopify/Product/"):
            raise ValueError("Invalid Shopify Product ID")

        # 2. Initialize Shopify client
        client = ShopifyAdminClient(
            shop=shop,
            access_token=access_token
        )

        # 3. Shopify GraphQL query
        graphql_query = """
        query GetProductDetails($productId: ID!) {
            product(id: $productId) {
                id
                title
                description
                descriptionHtml
                handle
                vendor
                productType
                status
                tags

                createdAt
                updatedAt
                publishedAt

                featuredImage {
                    url
                    altText
                }

                images(first: 50) {
                    nodes {
                        url
                        altText
                    }
                }

                priceRangeV2 {
                    minVariantPrice {
                        amount
                        currencyCode
                    }
                    maxVariantPrice {
                        amount
                        currencyCode
                    }
                }

                options {
                    id
                    name
                    values
                }

                totalInventory
                tracksInventory
                hasOnlyDefaultVariant
                hasOutOfStockVariants

                variants(first: 50) {
                    nodes {
                        id
                        title
                        sku
                        barcode
                        price
                        compareAtPrice
                        availableForSale
                        currentlyNotInStock
                        inventoryQuantity
                        selectedOptions {
                            name
                            value
                        }
                        image {
                            url
                            altText
                        }
                    }
                }
            }
        }
        """

        # 4. Prepare GraphQL variables
        variables = {
            "productId": product_id.strip()
        }

        # 5. Execute Shopify request
        result = await client.graphql(
            query=graphql_query,
            variables=variables
        )

        # 6. Validate response structure
        if not isinstance(result, dict):
            raise RuntimeError("Invalid Shopify response")

        product = result.get("product")

        if product is None:
            raise ValueError("Product not found in Shopify store")

        if not isinstance(product, dict):
            raise RuntimeError("Invalid product data returned by Shopify")

        logger.info(
            "Successfully retrieved product details: %s",
            product.get("id")
        )

        return {
            "success": True,
            "product": product
        }

    except ValueError:
        logger.warning("Invalid get_product_details arguments")
        raise

    except Exception:
        logger.exception("Failed to execute get_product_details")
        raise

async def get_product_collections(
    shop: str,
    access_token: str,
    search_query: str,
    limit: int = 10
):
    try:
        # 1. Validate input parameters
        if not shop or not access_token:
            raise ValueError("Shop and access token are required")

        if not search_query or not search_query.strip():
            raise ValueError("Search query cannot be empty")

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("Limit must be an integer")

        limit = min(max(limit, 1), 50)

        # 2. Initialize Shopify client
        client = ShopifyAdminClient(
            shop=shop,
            access_token=access_token
        )

        # 3. Shopify GraphQL query
        graphql_query = """
        query GetProductCollections(
            $first: Int!,
            $searchQuery: String!
        ) {
            collections(
                first: $first,
                query: $searchQuery
            ) {
                nodes {
                    id
                    title
                    handle
                    description
                    updatedAt

                    image {
                        url
                        altText
                    }

                    productsCount {
                        count
                        precision
                    }
                }

                pageInfo {
                    hasNextPage
                    endCursor
                }
            }
        }
        """

        # 4. Prepare GraphQL variables
        variables = {
            "first": limit,
            "searchQuery": search_query.strip()
        }

        # 5. Execute Shopify request
        result = await client.graphql(
            query=graphql_query,
            variables=variables
        )

        # 6. Validate response structure
        if not isinstance(result, dict):
            raise RuntimeError("Invalid Shopify response")

        collections_data = result.get("collections")

        if not isinstance(collections_data, dict):
            raise RuntimeError("Collections data missing in Shopify response")

        collections = collections_data.get("nodes")

        if not isinstance(collections, list):
            raise RuntimeError("Invalid collections list returned by Shopify")

        page_info = collections_data.get("pageInfo")

        logger.info(
            "Successfully retrieved %d collections",
            len(collections)
        )

        return {
            "success": True,
            "count": len(collections),
            "collections": collections,
            "page_info": page_info
        }

    except ValueError:
        logger.warning("Invalid get_product_collections arguments")
        raise

    except Exception:
        logger.exception("Failed to execute get_product_collections")
        raise

async def get_collection_products(
    shop: str,
    access_token: str,
    collection_id: str,
    limit: int = 50
):
    try:
        # 1. Validate input parameters
        if not shop or not access_token:
            raise ValueError("Shop and access token are required")

        if not collection_id or not collection_id.strip():
            raise ValueError("Collection ID cannot be empty")

        if not collection_id.startswith("gid://shopify/Collection/"):
            raise ValueError("Invalid Shopify Collection ID")

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("Limit must be an integer")

        limit = min(max(limit, 1), 50)

        # 2. Initialize Shopify client
        client = ShopifyAdminClient(
            shop=shop,
            access_token=access_token
        )

        # 3. Shopify GraphQL query
        graphql_query = """
        query GetCollectionProducts(
            $collectionId: ID!,
            $first: Int!
        ) {
            collection(id: $collectionId) {
                id
                title
                handle

                products(first: $first) {
                    nodes {
                        id
                        title
                        description
                        handle
                        vendor
                        productType
                        status
                        tags

                        featuredImage {
                            url
                            altText
                        }

                        priceRangeV2 {
                            minVariantPrice {
                                amount
                                currencyCode
                            }
                            maxVariantPrice {
                                amount
                                currencyCode
                            }
                        }

                        variants(first: 50) {
                            nodes {
                                id
                                title
                                sku
                                price
                                compareAtPrice
                                availableForSale

                                selectedOptions {
                                    name
                                    value
                                }
                            }
                        }
                    }

                    pageInfo {
                        hasNextPage
                        endCursor
                    }
                }
            }
        }
        """

        # 4. Prepare GraphQL variables
        variables = {
            "collectionId": collection_id.strip(),
            "first": limit
        }

        # 5. Execute Shopify request
        result = await client.graphql(
            query=graphql_query,
            variables=variables
        )

        # 6. Validate response structure
        if not isinstance(result, dict):
            raise RuntimeError("Invalid Shopify response")

        collection = result.get("collection")

        if collection is None:
            raise ValueError("Collection not found in Shopify store")

        if not isinstance(collection, dict):
            raise RuntimeError("Invalid collection data returned by Shopify")

        products_data = collection.get("products")

        if not isinstance(products_data, dict):
            raise RuntimeError("Products data missing in collection response")

        products = products_data.get("nodes")

        if not isinstance(products, list):
            raise RuntimeError("Invalid products list returned by Shopify")

        page_info = products_data.get("pageInfo")

        logger.info(
            "Successfully retrieved %d products from collection: %s",
            len(products),
            collection.get("title")
        )

        return {
            "success": True,
            "collection": {
                "id": collection.get("id"),
                "title": collection.get("title"),
                "handle": collection.get("handle")
            },
            "count": len(products),
            "products": products,
            "page_info": page_info
        }

    except ValueError:
        logger.warning("Invalid get_collection_products arguments")
        raise

    except Exception:
        logger.exception("Failed to execute get_collection_products")
        raise

async def add_to_cart(
    shop: str,
    access_token: str,
    variant_id: str,
    quantity: int = 1,
    cart_id: str = None
):
    try:
        # 1. Validate input parameters
        if not shop or not access_token:
            raise ValueError("Shop and Storefront access token are required")

        if not variant_id or not variant_id.strip():
            raise ValueError("Product Variant ID cannot be empty")

        if not variant_id.startswith("gid://shopify/ProductVariant/"):
            raise ValueError("Invalid Shopify Product Variant ID")

        if not isinstance(quantity, int) or isinstance(quantity, bool):
            raise ValueError("Quantity must be an integer")

        if quantity < 1:
            raise ValueError("Quantity must be greater than zero")

        if cart_id is not None:
            if not isinstance(cart_id, str) or not cart_id.strip():
                raise ValueError("Invalid Cart ID")

            if not cart_id.startswith("gid://shopify/Cart/"):
                raise ValueError("Invalid Shopify Cart ID")

        # 2. Initialize Shopify Storefront client
        client = ShopifyStorefrontClient(
            shop=shop,
            access_token=access_token
        )

        # 3. Determine cart operation
        if cart_id:

            # Add product to existing cart
            graphql_query = """
            mutation CartLinesAdd(
                $cartId: ID!,
                $lines: [CartLineInput!]!
            ) {
                cartLinesAdd(
                    cartId: $cartId,
                    lines: $lines
                ) {
                    cart {
                        id
                        checkoutUrl
                        totalQuantity

                        lines(first: 50) {
                            nodes {
                                id
                                quantity

                                merchandise {
                                    ... on ProductVariant {
                                        id
                                        title

                                        product {
                                            id
                                            title
                                        }
                                    }
                                }
                            }
                        }
                    }

                    userErrors {
                        field
                        message
                    }

                    warnings {
                        code
                        message
                    }
                }
            }
            """

            variables = {
                "cartId": cart_id.strip(),
                "lines": [
                    {
                        "merchandiseId": variant_id.strip(),
                        "quantity": quantity
                    }
                ]
            }

            operation = "cartLinesAdd"

        else:

            # Create new cart with the product
            graphql_query = """
            mutation CartCreate($input: CartInput) {
                cartCreate(input: $input) {
                    cart {
                        id
                        checkoutUrl
                        totalQuantity

                        lines(first: 50) {
                            nodes {
                                id
                                quantity

                                merchandise {
                                    ... on ProductVariant {
                                        id
                                        title

                                        product {
                                            id
                                            title
                                        }
                                    }
                                }
                            }
                        }
                    }

                    userErrors {
                        field
                        message
                    }

                    warnings {
                        code
                        message
                    }
                }
            }
            """

            variables = {
                "input": {
                    "lines": [
                        {
                            "merchandiseId": variant_id.strip(),
                            "quantity": quantity
                        }
                    ]
                }
            }

            operation = "cartCreate"

        # 4. Execute Shopify Storefront API request
        result = await client.graphql(
            query=graphql_query,
            variables=variables
        )

        # 5. Validate response structure
        if not isinstance(result, dict):
            raise RuntimeError("Invalid Shopify response")

        operation_result = result.get(operation)

        if not isinstance(operation_result, dict):
            raise RuntimeError(
                f"Invalid Shopify {operation} response"
            )

        # 6. Check Shopify user errors
        user_errors = operation_result.get("userErrors", [])

        if user_errors:
            raise ValueError(
                f"Shopify cart error: {user_errors}"
            )

        cart = operation_result.get("cart")

        if not isinstance(cart, dict):
            raise RuntimeError("Cart data missing in Shopify response")

        logger.info(
            "Successfully executed %s for variant: %s",
            operation,
            variant_id
        )

        # 7. Return cart details
        return {
            "success": True,
            "operation": operation,
            "cart": {
                "id": cart.get("id"),
                "checkout_url": cart.get("checkoutUrl"),
                "total_quantity": cart.get("totalQuantity"),
                "lines": cart.get("lines", {}).get("nodes", [])
            },
            "warnings": operation_result.get("warnings", [])
        }

    except ValueError:
        logger.warning("Invalid add_to_cart arguments")
        raise

    except Exception:
        logger.exception("Failed to execute add_to_cart")
        raise

async def update_cart(
    shop: str,
    access_token: str,
    cart_id: str,
    cart_line_id: str,
    quantity: int = None,
    variant_id: str = None
):
    try:
        if not shop or not access_token:
            raise ValueError("Shop and Storefront token are required")

        if not cart_id or not cart_id.startswith("gid://shopify/Cart/"):
            raise ValueError("Invalid cart ID")

        if not cart_line_id or not cart_line_id.startswith("gid://shopify/CartLine/"):
            raise ValueError("Invalid cart line ID")

        if quantity is None and variant_id is None:
            raise ValueError("Provide quantity or variant_id")

        if quantity is not None:
            if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 1:
                raise ValueError("Quantity must be a positive integer")

        if variant_id is not None:
            if not variant_id.startswith("gid://shopify/ProductVariant/"):
                raise ValueError("Invalid variant ID")

        client = ShopifyStorefrontClient(
            shop=shop,
            access_token=access_token
        )

        graphql_query = """
        mutation CartLinesUpdate(
            $cartId: ID!,
            $lines: [CartLineUpdateInput!]!
        ) {
            cartLinesUpdate(
                cartId: $cartId,
                lines: $lines
            ) {
                cart {
                    id
                    checkoutUrl
                    totalQuantity
                    lines(first: 50) {
                        nodes {
                            id
                            quantity
                            merchandise {
                                ... on ProductVariant {
                                    id
                                    title
                                    product {
                                        id
                                        title
                                    }
                                }
                            }
                        }
                    }
                }
                userErrors {
                    field
                    message
                }
                warnings {
                    code
                    message
                }
            }
        }
        """

        line = {"id": cart_line_id}

        if quantity is not None:
            line["quantity"] = quantity

        if variant_id is not None:
            line["merchandiseId"] = variant_id

        variables = {
            "cartId": cart_id,
            "lines": [line]
        }

        result = await client.graphql(
            query=graphql_query,
            variables=variables
        )

        operation_result = result.get("cartLinesUpdate")

        if not operation_result:
            raise RuntimeError("Invalid Shopify response")

        user_errors = operation_result.get("userErrors", [])

        if user_errors:
            raise ValueError(f"Shopify cart error: {user_errors}")

        cart = operation_result.get("cart")

        if not cart:
            raise RuntimeError("Updated cart not returned")

        return {
            "success": True,
            "operation": "cartLinesUpdate",
            "cart": {
                "id": cart.get("id"),
                "checkout_url": cart.get("checkoutUrl"),
                "total_quantity": cart.get("totalQuantity"),
                "lines": cart.get("lines", {}).get("nodes", [])
            },
            "warnings": operation_result.get("warnings", [])
        }

    except ValueError:
        logger.warning("Invalid update_cart arguments")
        raise

    except Exception:
        logger.exception("Failed to update cart")
        raise

TOOL_REGISTRY = {
    "get_store_products": get_store_products,
    "get_product_details": get_product_details,
    "get_product_collections": get_product_collections,
    "get_collection_products": get_collection_products,
    "add_to_cart": add_to_cart
}




async def execute_tool(
    tool_name: str,
    arguments: str,
    shop: str,
    access_token: str,
):
    # 1. Find the Python function
    function = TOOL_REGISTRY.get(tool_name)

    logger.info(f"Executing tool: {tool_name} with arguments: {arguments}")

    if not function:
        raise ValueError(f"Unknown tool: {tool_name}")

    try:
        # 2. Parse arguments generated by LLM
        parsed_arguments = json.loads(arguments)
        tool_access_token = access_token
        if tool_name in STOREFRONT_TOOLS:
            db = SessionLocal()
            try:
                tool_access_token = get_storefront_access_token(db, shop)
            finally:
                db.close()
        # 3. Execute the actual Python function
        result = await function(
            shop=shop,
            access_token=tool_access_token,
            **parsed_arguments
        )

        return result

    except Exception:
        logger.exception("Tool execution failed: %s", tool_name)
        raise

