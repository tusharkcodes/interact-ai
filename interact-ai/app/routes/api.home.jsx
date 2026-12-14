import { authenticate } from "../shopify.server";

const BACKEND_URL = process.env.BACKEND_URL || "http://127.0.0.1:8000";

export async function loader({ request }) {
  // Verify the request using Shopify's server-side authentication.
  const { session } = await authenticate.admin(request);

  // Forward the ID token that the React frontend sent to this loader.
  const authorization = request.headers.get("Authorization");
  console.log("Testing authorization header:", authorization);

  if (!authorization?.startsWith("Bearer ")) {
    return Response.json({ error: "Missing bearer token" }, { status: 401 });
  }

  try {
    const response = await fetch(`${BACKEND_URL}/api/shop/dashboard`, {
      headers: {
        Accept: "application/json",
        Authorization: authorization,
      },
    });

    const data = await response.json();

    if (!response.ok) {
      console.error("FastAPI dashboard failed:", response.status, data);

      return Response.json(data, {
        status: response.status,
      });
    }

    return Response.json(data);
  } catch (error) {
    console.error("Dashboard proxy error:", error);

    return Response.json(
      { error: "Could not reach backend dashboard API" },
      { status: 502 },
    );
  }
}
