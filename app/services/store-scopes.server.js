
const BACKEND_URL =
  process.env.BACKEND_URL || "http://127.0.0.1:8000";

const INTERNAL_SYNC_SECRET = process.env.INTERNAL_SYNC_SECRET;

export async function syncShopScopes(shop, scopes) {
  if (!INTERNAL_SYNC_SECRET) {
    throw new Error("INTERNAL_SYNC_SECRET is missing");
  }

  const response = await fetch(
    `${BACKEND_URL}/api/internal/shops/scopes`,
    {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        "X-Internal-Secret": INTERNAL_SYNC_SECRET,
      },
      body: JSON.stringify({
        shop_domain: shop,
        granted_scopes: scopes,
      }),
    }
  );

  if (!response.ok) {
    const errorBody = await response.text();

    throw new Error(
      `Shop scopes sync failed (${response.status}): ${errorBody}`
    );
  }

  return response.json();
}
