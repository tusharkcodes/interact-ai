const BACKEND_URL = process.env.BACKEND_URL;

const INTERNAL_SYNC_SECRET = process.env.INTERNAL_SYNC_SECRET;

console.log("What is the BACKEND_URL?", BACKEND_URL);
export async function syncInstalledShop(shop) {
  console.log("What is the Internal Sync Secret?", INTERNAL_SYNC_SECRET);
  if (!INTERNAL_SYNC_SECRET) {
    throw new Error("INTERNAL_SYNC_SECRET is missing");
  }

  const response = await fetch(
    `${BACKEND_URL}/api/internal/shops/install`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Internal-Secret": INTERNAL_SYNC_SECRET,
      },
      body: JSON.stringify({ shop_domain: shop }),
    },
  );

  if (!response.ok) {
    const errorBody = await response.text();

    throw new Error(
      `Shop sync failed (${response.status}): ${errorBody}`,
    );
  }

  return response.json();
}