export async function getHomeDashboard() {
  if (!window.shopify?.idToken) {
    throw new Error(
      "Shopify App Bridge is not initialized. Open the app inside Shopify Admin.",
    );
  }

  const token = await window.shopify.idToken();

  const response = await fetch("/api/home", {
    method: "GET",
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/json",
    },
  });

  if (!response.ok) {
    throw new Error(`API Error: ${response.status}`);
  }

  // Read the response body only once.
  const data = await response.json();

  console.log("Response Body:", data);

  if (!response.ok) {
    throw new Error(
      data.detail ||
        data.error ||
        `Dashboard request failed: ${response.status}`,
    );
  }

  return data;
}
