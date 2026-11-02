
const BACKEND_URL =
  process.env.BACKEND_URL || "http://127.0.0.1:8000";

const INTERNAL_SYNC_SECRET = process.env.INTERNAL_SYNC_SECRET;

export async function syncInstalledShop(admin, shop) {
  if (!INTERNAL_SYNC_SECRET) {
    throw new Error("INTERNAL_SYNC_SECRET is missing");
  }

  // 1. Fetch store information from Shopify
  const response = await admin.graphql(`
    query GetShopDetails {
      shop {
        id
        name
        email
        contactEmail
        currencyCode
        ianaTimezone
        myshopifyDomain
      }
    }
  `);

  const result = await response.json();

  if (result.errors || !result.data?.shop) {
    throw new Error("Failed to fetch Shopify store details");
  }

  const shopDetails = result.data.shop;

  // 2. Send store information to FastAPI
  const backendResponse = await fetch(
    `${BACKEND_URL}/api/internal/shops/install`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Internal-Secret": INTERNAL_SYNC_SECRET,
      },
      body: JSON.stringify({
        shop_domain: shopDetails.myshopifyDomain || shop,
        shop_name: shopDetails.name,
        shop_owner_email: shopDetails.contactEmail || shopDetails.email,
        currency: shopDetails.currencyCode,
        timezone: shopDetails.ianaTimezone,
      }),
    }
  );

  if (!backendResponse.ok) {
    throw new Error(
      `Shop sync failed (${backendResponse.status}): ${await backendResponse.text()}`
    );
  }

  return backendResponse.json();
}
