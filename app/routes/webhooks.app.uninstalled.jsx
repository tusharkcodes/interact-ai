
import { authenticate } from "../shopify.server";
import db from "../db.server";
import { markShopUninstalled } from "../services/store-uninstall.server";



export const action = async ({ request }) => {
  const { shop, session, topic } = await authenticate.webhook(request);

  console.log(`Received ${topic} webhook for ${shop}`);

  if (topic !== "APP_UNINSTALLED") {
    return new Response("Unexpected webhook topic", { status: 400 });
  }

  // Sync the uninstall status to FastAPI/PostgreSQL.
  await markShopUninstalled(shop);

  // Delete Shopify session records if they still exist.
  if (session) {
    await db.session.deleteMany({ where: { shop } });
  }

  return new Response(null, { status: 200 });
};
