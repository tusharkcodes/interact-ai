
import { authenticate } from "../shopify.server";
import { syncCustomerDataRequest } from "../services/privacy-sync.server";

export async function action({ request }) {
  const { payload, shop, topic } =
    await authenticate.webhook(request);

  if (topic !== "CUSTOMERS_DATA_REQUEST") {
    return new Response("Unexpected webhook topic", { status: 400 });
  }

  const customerId = payload.customer?.id;
  const requestId = payload.data_request?.id;

  if (customerId == null || requestId == null) {
    return new Response("Missing request information", { status: 400 });
  }

  await syncCustomerDataRequest(shop, customerId, requestId);

  return new Response(null, { status: 200 });
}
