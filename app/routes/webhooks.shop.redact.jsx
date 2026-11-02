
import { authenticate } from "../shopify.server";
import { syncShopRedaction } from "../services/privacy-sync.server";

export async function action({ request }) {
  const { shop, topic } = await authenticate.webhook(request);

  if (topic !== "SHOP_REDACT") {
    return new Response("Unexpected webhook topic", { status: 400 });
  }

  await syncShopRedaction(shop);

  return new Response(null, { status: 200 });
}
