
import { authenticate } from "../shopify.server";

export const action = async ({ request }) => {
  const { payload, topic, shop } =
    await authenticate.webhook(request);

  if (topic !== "SHOP_REDACT") {
    return new Response("Unexpected webhook topic", {
      status: 400,
    });
  }

  console.log("Shop redaction request received", {
    shop,
    shopId: payload.shop_id,
  });

  // TODO: Delete this shop's application data from
  // FastAPI/PostgreSQL and any other applicable storage.

  return new Response(null, { status: 200 });
};
