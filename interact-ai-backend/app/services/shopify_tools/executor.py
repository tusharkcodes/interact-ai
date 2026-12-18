
import logging
import json
from app.services.shopify_tools.admin_client import ShopifyAdminClient
logger = logging.getLogger(__name__)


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


TOOL_REGISTRY = {
    "get_store_products": get_store_products,
    "get_product_details": get_product_details,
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

        # 3. Execute the actual Python function
        result = await function(
            shop=shop,
            access_token=access_token,
            **parsed_arguments
        )

        return result

    except Exception:
        logger.exception("Tool execution failed: %s", tool_name)
        raise



# query GetProductDetails($productId: ID!) {
#   product(id: $productId) {
#     id
#     title
#     description
#     descriptionHtml
#     handle
#     vendor
#     productType
#     status
#     tags

#     createdAt
#     updatedAt
#     publishedAt
#     templateSuffix

#     legacyResourceId
#     onlineStoreUrl
#     onlineStorePreviewUrl

#     isGiftCard
#     requiresSellingPlan
#     hasOnlyDefaultVariant
#     hasOutOfStockVariants
#     tracksInventory
#     totalInventory

#     priceRangeV2 {
#       minVariantPrice {
#         amount
#         currencyCode
#       }
#       maxVariantPrice {
#         amount
#         currencyCode
#       }
#     }

#     compareAtPriceRange {
#       minVariantPrice {
#         amount
#         currencyCode
#       }
#       maxVariantPrice {
#         amount
#         currencyCode
#       }
#     }

#     options {
#       id
#       name
#       values
#       position
#     }

#     variants(first: 100) {
#       nodes {
#         id
#         title
#         displayName
#         sku
#         barcode
#         price
#         compareAtPrice
#         taxable
#         taxCode
#         availableForSale
#         currentlyNotInStock
#         inventoryQuantity
#         inventoryPolicy
#         selectedOptions {
#           name
#           value
#         }
#         image {
#           id
#           url
#           altText
#           width
#           height
#         }
#       }
#     }

#     variantsCount {
#       count
#       precision
#     }

#     featuredMedia {
#       id
#       alt
#       mediaContentType
#     }

#     media(first: 50) {
#       nodes {
#         id
#         alt
#         mediaContentType
#       }
#     }

#     mediaCount {
#       count
#       precision
#     }

#     featuredImage {
#       id
#       url
#       altText
#       width
#       height
#     }

#     images(first: 50) {
#       nodes {
#         id
#         url
#         altText
#         width
#         height
#       }
#     }

#     seo {
#       title
#       description
#     }

#     collections(first: 50) {
#       nodes {
#         id
#         title
#         handle
#       }
#     }

#     category {
#       id
#       name
#     }

#     availablePublicationsCount {
#       count
#       precision
#     }

#     resourcePublicationsCount {
#       count
#       precision
#     }

#     sellingPlanGroupsCount {
#       count
#       precision
#     }

#     metafields(first: 50) {
#       nodes {
#         id
#         namespace
#         key
#         value
#         type
#       }
#     }
#   }
# }



# Tool Schema 
# {
#   "name": "get_product_details",
#   "description": "Get selected details of a Shopify product by its product ID.",
#   "parameters": {
#     "type": "object",
#     "properties": {
#       "product_id": {
#         "type": "string",
#         "description": "Shopify Product GID returned by get_store_products."
#       },
#       "fields": {
#         "type": "array",
#         "items": {
#           "type": "string",
#           "enum": [
#             "id",
#             "title",
#             "description",
#             "descriptionHtml",
#             "handle",
#             "vendor",
#             "productType",
#             "status",
#             "tags",
#             "createdAt",
#             "updatedAt",
#             "publishedAt",
#             "totalInventory",
#             "tracksInventory",
#             "hasOnlyDefaultVariant",
#             "hasOutOfStockVariants",
#             "isGiftCard",
#             "onlineStoreUrl",
#             "onlineStorePreviewUrl",
#             "options",
#             "variants",
#             "variantsCount",
#             "media",
#             "mediaCount",
#             "featuredMedia",
#             "priceRangeV2",
#             "compareAtPriceRange",
#             "seo",
#             "category",
#             "collections",
#             "metafields",
#             "availablePublicationsCount",
#             "requiresSellingPlan",
#             "templateSuffix",
#             "legacyResourceId"
#           ]
#         }
#       }
#     },
#     "required": ["product_id", "fields"],
#     "additionalProperties": false
#   }
# }