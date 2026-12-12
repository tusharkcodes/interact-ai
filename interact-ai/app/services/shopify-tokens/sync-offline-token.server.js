import { unauthenticated } from "../../shopify.server";

const BACKEND_URL = process.env.BACKEND_URL || "http://127.0.0.1:8000";
const INTERNAL_SYNC_SECRET = process.env.INTERNAL_SYNC_SECRET;

/**
 * Copy the offline session the Shopify library already refreshed into FastAPI.
 * Runs only on the server. The credential payload is never returned to the browser.
 */
export async function syncOfflineAccessToken(shop) {
  if (!INTERNAL_SYNC_SECRET) {
    throw new Error("INTERNAL_SYNC_SECRET is missing");
  }

  const { session } = await unauthenticated.admin(shop);
  if (!session?.accessToken) {
    throw new Error("Shopify offline session has no access token");
  }

  const response = await fetch(
    `${BACKEND_URL}/api/internal/shops/offline-token`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Internal-Secret": INTERNAL_SYNC_SECRET,
      },
      body: JSON.stringify({
        shop_domain: session.shop || shop,
        access_token: session.accessToken,
        refresh_token: session.refreshToken || null,
        expires_at: session.expires
          ? new Date(session.expires).toISOString()
          : null,
        scope: session.scope || null,
      }),
    }
  );

  if (!response.ok) {
    throw new Error(`Offline token sync failed (${response.status})`);
  }

  return response.json();
}
