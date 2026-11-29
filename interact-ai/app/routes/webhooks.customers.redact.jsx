
import { authenticate } from "../shopify.server";
import { syncCustomerRedaction } from "../services/privacy-sync.server";

export async function action({ request }) {
  const { payload, shop, topic } =
    await authenticate.webhook(request);

  if (topic !== "CUSTOMERS_REDACT") {
    return new Response("Unexpected webhook topic", { status: 400 });
  }

  const customerId = payload.customer?.id;

  if (customerId == null) {
    return new Response("Missing customer ID", { status: 400 });
  }

  await syncCustomerRedaction(shop, customerId);

  return new Response(null, { status: 200 });
}
