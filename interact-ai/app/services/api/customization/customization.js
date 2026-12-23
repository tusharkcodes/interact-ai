import api from "../api";

const CHANNEL = "store-widget";

export async function get_Widget_Customization(channel = CHANNEL) {
  return await api.get("/api/widget/customization", {
    params: { channel },
  });
}

export async function save_Widget_Customization(configs, channel = CHANNEL) {
  return await api.post(
    "/api/widget/customization",
    {
      channel,
      configs,
    },
    {
      headers: {
        "Content-Type": "application/json",
      },
    },
  );
}
