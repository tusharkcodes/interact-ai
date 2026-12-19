import { authenticate } from "../shopify.server";

const BACKEND_URL = process.env.BACKEND_URL || "http://127.0.0.1:8000";
const INTERNAL_SYNC_SECRET = process.env.INTERNAL_SYNC_SECRET;

function jsonResponse(data, status = 200) {
  return Response.json(data, { status });
}

function proxyShopDomain(request, session) {
  const url = new URL(request.url);
  return (
    session?.shop ||
    url.searchParams.get("shop") ||
    ""
  )
    .trim()
    .toLowerCase();
}

export async function action({ request }) {
  if (request.method !== "POST") {
    return jsonResponse({ detail: "Method not allowed" }, 405);
  }

  const { session } = await authenticate.public.appProxy(request);
  const proxyShop = proxyShopDomain(request, session);

  if (!proxyShop) {
    return jsonResponse({ detail: "Missing shop domain from app proxy." }, 400);
  }

  if (!INTERNAL_SYNC_SECRET) {
    return jsonResponse({ detail: "INTERNAL_SYNC_SECRET is missing." }, 500);
  }

  let payload;
  try {
    payload = await request.json();
  } catch {
    return jsonResponse({ detail: "Invalid JSON body." }, 400);
  }

  const message = String(payload?.message || "").trim();
  const requestedShop = String(payload?.shop_domain || "")
    .trim()
    .toLowerCase();
  const conversationId = payload?.conversation_id || null;

  if (!message) {
    return jsonResponse({ detail: "Message is required and cannot be empty." }, 400);
  }

  if (requestedShop && requestedShop !== proxyShop) {
    return jsonResponse(
      { detail: "Shop domain does not match the app proxy shop." },
      403,
    );
  }

  try {
    const response = await fetch(`${BACKEND_URL}/api/internal/storefront/chat`, {
      method: "POST",
      headers: {
        Accept: "application/json",
        "Content-Type": "application/json",
        "X-Internal-Secret": INTERNAL_SYNC_SECRET,
      },
      body: JSON.stringify({
        shop_domain: proxyShop,
        message,
        conversation_id: conversationId,
      }),
    });

    const data = await response.json().catch(() => ({
      detail: "Storefront chat backend returned an invalid response.",
    }));

    return jsonResponse(data, response.status);
  } catch (error) {
    console.error("Storefront chat proxy error:", error);
    return jsonResponse(
      { detail: "Could not reach backend storefront chat API." },
      502,
    );
  }
}

export async function loader() {
  return jsonResponse({ detail: "Method not allowed" }, 405);
}
