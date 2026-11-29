
const BACKEND_URL =
  process.env.BACKEND_URL || "http://127.0.0.1:8000";

const INTERNAL_SYNC_SECRET = process.env.INTERNAL_SYNC_SECRET;

async function sendPrivacyRequest(path, payload) {
  if (!INTERNAL_SYNC_SECRET) {
    throw new Error("INTERNAL_SYNC_SECRET is missing");
  }

  const response = await fetch(`${BACKEND_URL}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Internal-Secret": INTERNAL_SYNC_SECRET,
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(
      `Privacy sync failed (${response.status}): ${await response.text()}`
    );
  }

  return response.json();
}

export function syncShopRedaction(shop) {
  return sendPrivacyRequest("/api/internal/privacy/shop-redact", {
    shop_domain: shop,
  });
}

export function syncCustomerRedaction(shop, customerId) {
  return sendPrivacyRequest("/api/internal/privacy/customer-redact", {
    shop_domain: shop,
    customer_id: customerId,
  });
}

export function syncCustomerDataRequest(shop, customerId, requestId) {
  return sendPrivacyRequest("/api/internal/privacy/customer-data-request", {
    shop_domain: shop,
    customer_id: customerId,
    data_request_id: requestId,
  });
}
