import { authenticate } from "../../shopify.server";

/**
 * Authenticate a merchant admin request.
 * Shopify's library validates the session and refreshes an expiring offline
 * token in Prisma. This wrapper does not refresh tokens itself.
 */
export async function authenticateMerchant(request) {
  return authenticate.admin(request);
}
