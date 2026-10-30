
const BACKEND_URL =
  process.env.BACKEND_URL || "http://127.0.0.1:8000";

const INTERNAL_SYNC_SECRET = process.env.INTERNAL_SYNC_SECRET;

export async function markShopUninstalled(shop) {
  if (!INTERNAL_SYNC_SECRET) {
    throw new Error("INTERNAL_SYNC_SECRET is missing");
  }

  const response = await fetch(
    `${BACKEND_URL}/api/internal/shops/uninstall`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Internal-Secret": INTERNAL_SYNC_SECRET,
      },
      body: JSON.stringify({ shop_domain: shop }),
    }
  );

  if (!response.ok) {
    throw new Error(
      `Shop uninstall sync failed (${response.status}): ${await response.text()}`
    );
  }

  return response.json();
}
