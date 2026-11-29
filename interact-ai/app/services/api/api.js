import axios from "axios";

// Empty/same-origin baseURL so HTTPS (ngrok) can reach FastAPI via Vite proxy.
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "",
  timeout: 30000,
  headers: {
    Accept: "application/json",
  },
});

// Attach Shopify session token to every request
api.interceptors.request.use(
  async (config) => {
    const token = await window.shopify.idToken();

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

export default api;
