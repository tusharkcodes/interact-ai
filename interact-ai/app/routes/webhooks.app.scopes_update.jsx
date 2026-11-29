
import { authenticate } from "../shopify.server";
import db from "../db.server";
import { syncShopScopes } from "../services/store-scopes.server";

export const action = async ({ request }) => {
  const { payload, session, topic, shop } =
    await authenticate.webhook(request);

  if (topic !== "APP_SCOPES_UPDATE") {
    return new Response("Unexpected webhook topic", {
      status: 400,
    });
  }

  console.log(`Received ${topic} webhook for ${shop}`);

  const current = payload.current ?? [];

  // Update scopes in FastAPI/PostgreSQL.
  await syncShopScopes(shop, current);

  // Update Shopify's stored session scopes.
  if (session) {
    await db.session.update({
      where: { id: session.id },
      data: {
        scope: current.join(","),
      },
    });
  }

  return new Response(null, { status: 200 });
};
