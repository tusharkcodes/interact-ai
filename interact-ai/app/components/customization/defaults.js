export const CUSTOMIZATION_CHANNEL = "store-widget";

export const DEFAULT_WIDGET_CONFIGS = {
  appearance: {
    colors: {
      theme: "light",
      primary: "#111111",
      background: "#ffffff",
      headerBackground: "#ffffff",
      headerText: "#111111",
      accent: "#16a34a",
    },
    typography: {
      fontFamily: "Inter, sans-serif",
      fontSize: 14,
      fontWeight: "400",
    },
    dimensions: {
      width: 360,
      height: 520,
      borderRadius: 16,
    },
    position: {
      placement: "bottom-right",
      offsetX: 20,
      offsetY: 20,
    },
    header: {
      title: "Chat with us",
      subtitle: "We usually reply in a few minutes",
      showClose: true,
    },
  },
  messages: {
    user: {
      background: "#111111",
      text: "#ffffff",
      borderRadius: 16,
    },
    agent: {
      background: "#f3f4f6",
      text: "#111111",
      borderRadius: 16,
    },
    timestamps: {
      enabled: true,
      format: "12h",
    },
    typing: {
      enabled: true,
      style: "dots",
      text: "Thinking…",
    },
  },
};

export function mergeWidgetConfigs(saved) {
  const source = saved && typeof saved === "object" ? saved : {};
  return {
    ...DEFAULT_WIDGET_CONFIGS,
    ...source,
    appearance: {
      ...DEFAULT_WIDGET_CONFIGS.appearance,
      ...(source.appearance || {}),
      colors: {
        ...DEFAULT_WIDGET_CONFIGS.appearance.colors,
        ...(source.appearance?.colors || {}),
      },
      typography: {
        ...DEFAULT_WIDGET_CONFIGS.appearance.typography,
        ...(source.appearance?.typography || {}),
      },
      dimensions: {
        ...DEFAULT_WIDGET_CONFIGS.appearance.dimensions,
        ...(source.appearance?.dimensions || {}),
      },
      position: {
        ...DEFAULT_WIDGET_CONFIGS.appearance.position,
        ...(source.appearance?.position || {}),
      },
      header: {
        ...DEFAULT_WIDGET_CONFIGS.appearance.header,
        ...(source.appearance?.header || {}),
      },
    },
    messages: {
      ...DEFAULT_WIDGET_CONFIGS.messages,
      ...(source.messages || {}),
      user: {
        ...DEFAULT_WIDGET_CONFIGS.messages.user,
        ...(source.messages?.user || {}),
      },
      agent: {
        ...DEFAULT_WIDGET_CONFIGS.messages.agent,
        ...(source.messages?.agent || {}),
      },
      timestamps: {
        ...DEFAULT_WIDGET_CONFIGS.messages.timestamps,
        ...(source.messages?.timestamps || {}),
      },
      typing: {
        ...DEFAULT_WIDGET_CONFIGS.messages.typing,
        ...(source.messages?.typing || {}),
      },
    },
  };
}

export function setNestedValue(source, path, value) {
  const next = structuredClone(source);
  const keys = path.split(".");
  let cursor = next;
  keys.forEach((key, index) => {
    if (index === keys.length - 1) {
      cursor[key] = value;
      return;
    }
    cursor[key] = cursor[key] && typeof cursor[key] === "object" ? cursor[key] : {};
    cursor = cursor[key];
  });
  return next;
}
