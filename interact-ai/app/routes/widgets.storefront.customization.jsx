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

export async function loader({ request }) {
  const { session } = await authenticate.public.appProxy(request);
  const proxyShop = proxyShopDomain(request, session);

  if (!proxyShop) {
    return jsonResponse({ detail: "Missing shop domain from app proxy." }, 400);
  }

  if (!INTERNAL_SYNC_SECRET) {
    return jsonResponse({ detail: "INTERNAL_SYNC_SECRET is missing." }, 500);
  }

  const url = new URL(request.url);
  const requestedShop = String(url.searchParams.get("shop_domain") || "")
    .trim()
    .toLowerCase();
  const channel = String(url.searchParams.get("channel") || "store-widget")
    .trim()
    .toLowerCase();

  if (requestedShop && requestedShop !== proxyShop) {
    return jsonResponse(
      { detail: "Shop domain does not match the app proxy shop." },
      403,
    );
  }

  try {
    const backendUrl = new URL(
      `${BACKEND_URL}/api/widget/storefront/customization`,
    );
    backendUrl.searchParams.set("shop_domain", proxyShop);
    backendUrl.searchParams.set("channel", channel || "store-widget");

    const response = await fetch(backendUrl, {
      method: "GET",
      headers: {
        Accept: "application/json",
        "X-Internal-Secret": INTERNAL_SYNC_SECRET,
      },
    });

    const data = await response.json().catch(() => ({
      detail: "Storefront customization backend returned an invalid response.",
    }));

    return jsonResponse(data, response.status);
  } catch (error) {
    console.error("Storefront customization proxy error:", error);
    return jsonResponse(
      { detail: "Could not reach backend storefront customization API." },
      502,
    );
  }
}

export async function action() {
  return jsonResponse({ detail: "Method not allowed" }, 405);
}
