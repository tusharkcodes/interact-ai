import { authenticateMerchant } from "./services/shopify-tokens/session.server";
import { syncOfflineAccessToken } from "./services/shopify-tokens/sync-offline-token.server";

export async function verifyShopWithBackend(request) {
  const { session } = await authenticateMerchant(request);
  return syncOfflineAccessToken(session.shop);
}
