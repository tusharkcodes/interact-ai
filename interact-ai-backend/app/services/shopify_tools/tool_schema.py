GET_STORE_PRODUCTS_TOOL = {
    "type": "function",
    "function": {
        "name": "get_store_products",
        "description": """
        Search products in the connected Shopify store.

        Shopify search fields:
        - title: Search product titles.
        - tag: Search product tags.
        - vendor: Search product vendors.
        - product_type: Search product types.

        Use Shopify search syntax.
        Use OR when either condition can match.
        Use AND when both conditions must match.
        """,
        "parameters": {
            "type": "object",
            "properties": {
                "search_query": {
                    "type": "string",
                    "description": "Shopify product search query."
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum products to retrieve."
                }
            },
            "required": ["search_query", "limit"],
            "additionalProperties": False
        }
    }
}