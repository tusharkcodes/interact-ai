import { CSSProperties, FormEvent, useEffect, useMemo, useRef, useState } from "react";

type Message = {
  text: string;
  sender: "user" | "bot";
  createdAt: number;
};

type ChatProps = {
  title: string;
};

type ShopifyWindow = Window & {
  Shopify?: {
    shop?: string;
  };
};

type WidgetConfigs = {
  appearance: {
    colors: {
      theme: string;
      primary: string;
      background: string;
      headerBackground: string;
      headerText: string;
      accent: string;
    };
    typography: {
      fontFamily: string;
      fontSize: number;
      fontWeight: string;
    };
    dimensions: {
      width: number;
      height: number;
      borderRadius: number;
    };
    position: {
      placement: string;
      offsetX: number;
      offsetY: number;
    };
    header: {
      title: string;
      subtitle: string;
      showClose: boolean;
    };
  };
  messages: {
    user: { background: string; text: string; borderRadius: number };
    agent: { background: string; text: string; borderRadius: number };
    timestamps: { enabled: boolean; format: string };
    typing: { enabled: boolean; style: string; text: string };
  };
  behavior: {
    animation: { open: string; close: string };
    welcomePopup: { enabled: boolean; text: string };
  };
  content: {
    welcomeMessage: { enabled: boolean; text: string };
    suggestions: { enabled: boolean };
  };
};

const DEFAULT_SUGGESTIONS = [
  "Where is my order?",
  "Do you ship internationally?",
  "What is your return policy?",
];

const ANIMATION_MS = 240;

const WIDGET_KEYFRAMES = `
@keyframes interactAiPulse {
  0%, 80%, 100% { transform: translateY(0); opacity: 0.4; }
  40% { transform: translateY(-3px); opacity: 1; }
}
@keyframes interactAiFadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes interactAiFadeOut { from { opacity: 1; } to { opacity: 0; } }
@keyframes interactAiSlideIn { from { opacity: 0; transform: translateY(24px); } to { opacity: 1; transform: translateY(0); } }
@keyframes interactAiSlideOut { from { opacity: 1; transform: translateY(0); } to { opacity: 0; transform: translateY(24px); } }
@keyframes interactAiScaleIn { from { opacity: 0; transform: scale(0.86); } to { opacity: 1; transform: scale(1); } }
@keyframes interactAiScaleOut { from { opacity: 1; transform: scale(1); } to { opacity: 0; transform: scale(0.86); } }
`;

function getShopDomain() {
  return ((window as ShopifyWindow).Shopify?.shop || "").trim().toLowerCase();
}

function errorText(data: unknown, fallback: string) {
  if (!data || typeof data !== "object") return fallback;
  const detail = (data as { detail?: unknown }).detail;
  if (typeof detail === "string" && detail.trim()) return detail;
  return fallback;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

function readString(source: Record<string, unknown>, key: string): string | null {
  return typeof source[key] === "string" ? source[key] : null;
}

function readNumber(source: Record<string, unknown>, key: string): number | null {
  return typeof source[key] === "number" && Number.isFinite(source[key])
    ? source[key]
    : null;
}

function readBoolean(
  source: Record<string, unknown>,
  key: string,
): boolean | null {
  return typeof source[key] === "boolean" ? source[key] : null;
}

function parseConfigs(saved: unknown): WidgetConfigs | null {
  if (!isRecord(saved)) return null;

  const appearance = isRecord(saved.appearance) ? saved.appearance : null;
  const messages = isRecord(saved.messages) ? saved.messages : null;
  const behavior = isRecord(saved.behavior) ? saved.behavior : null;
  const content = isRecord(saved.content) ? saved.content : null;
  if (!appearance || !messages || !behavior || !content) return null;

  const colors = isRecord(appearance.colors) ? appearance.colors : null;
  const typography = isRecord(appearance.typography) ? appearance.typography : null;
  const dimensions = isRecord(appearance.dimensions) ? appearance.dimensions : null;
  const position = isRecord(appearance.position) ? appearance.position : null;
  const header = isRecord(appearance.header) ? appearance.header : null;
  const user = isRecord(messages.user) ? messages.user : null;
  const agent = isRecord(messages.agent) ? messages.agent : null;
  const timestamps = isRecord(messages.timestamps) ? messages.timestamps : null;
  const typing = isRecord(messages.typing) ? messages.typing : null;
  const animation = isRecord(behavior.animation) ? behavior.animation : null;
  const welcomePopup = isRecord(behavior.welcomePopup)
    ? behavior.welcomePopup
    : null;
  const welcomeMessage = isRecord(content.welcomeMessage)
    ? content.welcomeMessage
    : null;
  const suggestions = isRecord(content.suggestions) ? content.suggestions : null;

  if (
    !colors ||
    !typography ||
    !dimensions ||
    !position ||
    !header ||
    !user ||
    !agent ||
    !timestamps ||
    !typing ||
    !animation ||
    !welcomePopup ||
    !welcomeMessage ||
    !suggestions
  ) {
    return null;
  }

  const parsed: WidgetConfigs = {
    appearance: {
      colors: {
        theme: readString(colors, "theme") ?? "",
        primary: readString(colors, "primary") ?? "",
        background: readString(colors, "background") ?? "",
        headerBackground: readString(colors, "headerBackground") ?? "",
        headerText: readString(colors, "headerText") ?? "",
        accent: readString(colors, "accent") ?? "",
      },
      typography: {
        fontFamily: readString(typography, "fontFamily") ?? "",
        fontSize: readNumber(typography, "fontSize") ?? 0,
        fontWeight: readString(typography, "fontWeight") ?? "",
      },
      dimensions: {
        width: readNumber(dimensions, "width") ?? 0,
        height: readNumber(dimensions, "height") ?? 0,
        borderRadius: readNumber(dimensions, "borderRadius") ?? 0,
      },
      position: {
        placement: readString(position, "placement") ?? "",
        offsetX: readNumber(position, "offsetX") ?? 0,
        offsetY: readNumber(position, "offsetY") ?? 0,
      },
      header: {
        title: readString(header, "title") ?? "",
        subtitle: readString(header, "subtitle") ?? "",
        showClose: readBoolean(header, "showClose") ?? false,
      },
    },
    messages: {
      user: {
        background: readString(user, "background") ?? "",
        text: readString(user, "text") ?? "",
        borderRadius: readNumber(user, "borderRadius") ?? 0,
      },
      agent: {
        background: readString(agent, "background") ?? "",
        text: readString(agent, "text") ?? "",
        borderRadius: readNumber(agent, "borderRadius") ?? 0,
      },
      timestamps: {
        enabled: readBoolean(timestamps, "enabled") ?? false,
        format: readString(timestamps, "format") ?? "",
      },
      typing: {
        enabled: readBoolean(typing, "enabled") ?? false,
        style: readString(typing, "style") ?? "",
        text: readString(typing, "text") ?? "",
      },
    },
    behavior: {
      animation: {
        open: readString(animation, "open") ?? "",
        close: readString(animation, "close") ?? "",
      },
      welcomePopup: {
        enabled: readBoolean(welcomePopup, "enabled") ?? false,
        text: readString(welcomePopup, "text") ?? "",
      },
    },
    content: {
      welcomeMessage: {
        enabled: readBoolean(welcomeMessage, "enabled") ?? false,
        text: readString(welcomeMessage, "text") ?? "",
      },
      suggestions: {
        enabled: readBoolean(suggestions, "enabled") ?? false,
      },
    },
  };

  if (
    !parsed.appearance.colors.primary ||
    !parsed.appearance.colors.background ||
    !parsed.appearance.colors.accent ||
    !parsed.appearance.typography.fontFamily ||
    !parsed.appearance.dimensions.width ||
    !parsed.appearance.dimensions.height
  ) {
    return null;
  }

  return parsed;
}

function formatTime(timestamp: number, format: string) {
  return new Date(timestamp).toLocaleTimeString([], {
    hour: "numeric",
    minute: "2-digit",
    hour12: format !== "24h",
  });
}

function animationCss(kind: "open" | "close", style: string) {
  if (!style || style === "none") return undefined;
  const label = style.charAt(0).toUpperCase() + style.slice(1);
  if (!["Fade", "Slide", "Scale"].includes(label)) return undefined;
  return `interactAi${label}${kind === "open" ? "In" : "Out"} ${ANIMATION_MS}ms ease${kind === "close" ? " forwards" : ""}`;
}

function welcomeMessages(configs: WidgetConfigs): Message[] {
  if (
    configs.content.welcomeMessage.enabled &&
    configs.content.welcomeMessage.text.trim()
  ) {
    return [
      {
        text: configs.content.welcomeMessage.text.trim(),
        sender: "bot",
        createdAt: Date.now(),
      },
    ];
  }
  return [];
}

export function Chat({ title }: ChatProps) {
  const [open, setOpen] = useState(false);
  const [panelMounted, setPanelMounted] = useState(false);
  const [panelAnimation, setPanelAnimation] = useState<string | undefined>();
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [configs, setConfigs] = useState<WidgetConfigs | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const messagesRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const closeTimerRef = useRef<number | null>(null);
  const [usedSuggestion, setUsedSuggestion] = useState(false);

  const isLeft = configs?.appearance.position.placement === "bottom-left";
  const headerTitle = configs?.appearance.header.title.trim() || title;

  useEffect(() => {
    let cancelled = false;

    async function loadCustomization() {
      const shopDomain = getShopDomain();
      if (!shopDomain) return;

      try {
        const params = new URLSearchParams({
          shop_domain: shopDomain,
          channel: "store-widget",
        });
        const response = await fetch(
          `/apps/interact-ai/storefront/customization?${params.toString()}`,
          { headers: { Accept: "application/json" } },
        );
        const data = await response.json().catch(() => null);
        if (!response.ok) {
          throw new Error(
            errorText(data, `Customization request failed (${response.status}).`),
          );
        }
        const next = parseConfigs(data?.widget_settings?.configs);
        if (!next) {
          throw new Error("Customization response is missing widget settings.");
        }
        if (!cancelled) {
          setConfigs(next);
          setMessages(welcomeMessages(next));
        }
      } catch (error) {
        console.error("Could not load widget customization.", error);
      }
    }

    loadCustomization();
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (open) {
      inputRef.current?.focus();
    }
  }, [open]);

  useEffect(() => {
    const el = messagesRef.current;
    if (el) {
      el.scrollTop = el.scrollHeight;
    }
  }, [messages, sending]);

  useEffect(() => {
    return () => {
      if (closeTimerRef.current) window.clearTimeout(closeTimerRef.current);
    };
  }, []);

  function openWidget() {
    if (!configs) return;
    if (closeTimerRef.current) {
      window.clearTimeout(closeTimerRef.current);
      closeTimerRef.current = null;
    }
    setPanelMounted(true);
    setOpen(true);
    setPanelAnimation(animationCss("open", configs.behavior.animation.open));
  }

  function closeWidget() {
    if (!configs) return;
    setOpen(false);
    const closeAnimation = animationCss("close", configs.behavior.animation.close);
    if (!closeAnimation) {
      setPanelMounted(false);
      setPanelAnimation(undefined);
      return;
    }
    setPanelAnimation(closeAnimation);
    closeTimerRef.current = window.setTimeout(() => {
      setPanelMounted(false);
      setPanelAnimation(undefined);
      closeTimerRef.current = null;
    }, ANIMATION_MS);
  }

  async function sendMessage(question: string) {
    const trimmed = question.trim();
    if (!trimmed || sending) return;

    const shopDomain = getShopDomain();
    setMessages((prev) => [
      ...prev,
      { text: trimmed, sender: "user", createdAt: Date.now() },
    ]);
    setInput("");
    setUsedSuggestion(true);

    if (!shopDomain) {
      setMessages((prev) => [
        ...prev,
        {
          text: "Could not detect the shop domain for this storefront.",
          sender: "bot",
          createdAt: Date.now(),
        },
      ]);
      return;
    }

    setSending(true);
    try {
      const response = await fetch("/apps/interact-ai/chat", {
        method: "POST",
        headers: {
          Accept: "application/json",
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          shop_domain: shopDomain,
          message: trimmed,
          conversation_id: conversationId,
        }),
      });

      const data = await response.json().catch(() => null);
      if (!response.ok) {
        throw new Error(
          errorText(data, `Chat request failed (${response.status}).`),
        );
      }

      const nextConversationId =
        typeof data?.conversation_id === "string"
          ? data.conversation_id
          : conversationId;
      if (nextConversationId) {
        setConversationId(nextConversationId);
      }

      const answer =
        typeof data?.answer === "string" && data.answer.trim()
          ? data.answer.trim()
          : "No reply returned from the assistant.";

      setMessages((prev) => [
        ...prev,
        { text: answer, sender: "bot", createdAt: Date.now() },
      ]);
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Failed to reach the assistant.";
      setMessages((prev) => [
        ...prev,
        { text: message, sender: "bot", createdAt: Date.now() },
      ]);
    } finally {
      setSending(false);
    }
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await sendMessage(input);
  }

  const dockStyle = useMemo<CSSProperties>(
    () =>
      configs
        ? {
            position: "fixed",
            zIndex: 9999,
            display: "flex",
            flexDirection: "column",
            alignItems: isLeft ? "flex-start" : "flex-end",
            gap: 10,
            bottom: configs.appearance.position.offsetY,
            left: isLeft ? configs.appearance.position.offsetX : "auto",
            right: isLeft ? "auto" : configs.appearance.position.offsetX,
            fontFamily: configs.appearance.typography.fontFamily,
            fontSize: configs.appearance.typography.fontSize,
            fontWeight: configs.appearance.typography.fontWeight,
          }
        : {},
    [configs, isLeft],
  );

  if (!configs) return null;

  const showPopup =
    !open &&
    configs.behavior.welcomePopup.enabled &&
    configs.behavior.welcomePopup.text.trim();
  const showSuggestions =
    configs.content.suggestions.enabled && !usedSuggestion && !sending;

  return (
    <div id="interact-ai-widget">
      <style>{WIDGET_KEYFRAMES}</style>
      <div style={dockStyle}>
        {showPopup ? (
          <div
            style={{
              maxWidth: 220,
              padding: "10px 12px",
              borderRadius: 14,
              background: configs.appearance.colors.background,
              color: configs.appearance.colors.primary,
              boxShadow: "0 10px 24px rgba(17, 17, 17, 0.14)",
              lineHeight: 1.4,
            }}
          >
            {configs.behavior.welcomePopup.text}
          </div>
        ) : null}

        {panelMounted ? (
          <section
            id="interact-ai-panel"
            style={{
              position: "relative",
              right: "auto",
              bottom: "auto",
              width: `min(${configs.appearance.dimensions.width}px, calc(100vw - 32px))`,
              height: configs.appearance.dimensions.height,
              maxHeight: "calc(100vh - 48px)",
              background: configs.appearance.colors.background,
              color: configs.appearance.colors.primary,
              border: "1px solid #ddd",
              borderRadius: configs.appearance.dimensions.borderRadius,
              boxShadow: "0 8px 30px #0003",
              display: "flex",
              flexDirection: "column",
              overflow: "hidden",
              animation: panelAnimation,
            }}
          >
            <header
              id="interact-ai-header"
              style={{
                display: "flex",
                alignItems: "flex-start",
                justifyContent: "space-between",
                padding: 16,
                background: configs.appearance.colors.headerBackground,
                color: configs.appearance.colors.headerText,
              }}
            >
              <div>
                <strong id="interact-ai-title">{headerTitle}</strong>
                {configs.appearance.header.subtitle ? (
                  <div style={{ fontSize: 12, opacity: 0.72, marginTop: 2 }}>
                    {configs.appearance.header.subtitle}
                  </div>
                ) : null}
              </div>
              {configs.appearance.header.showClose ? (
                <button
                  id="interact-ai-close"
                  type="button"
                  aria-label="Close chat"
                  onClick={closeWidget}
                  style={{
                    border: "none",
                    background: "transparent",
                    color: "inherit",
                    fontSize: 24,
                    cursor: "pointer",
                  }}
                >
                  ×
                </button>
              ) : null}
            </header>

            <div
              id="interact-ai-messages"
              aria-live="polite"
              ref={messagesRef}
              style={{ flex: 1, overflowY: "auto", padding: 14 }}
            >
              {messages.map((message, index) => {
                const bubble =
                  message.sender === "user"
                    ? configs.messages.user
                    : configs.messages.agent;
                return (
                  <div
                    key={`${message.sender}-${index}`}
                    className={`interact-ai-message ${message.sender}`}
                    style={{
                      maxWidth: "85%",
                      padding: "10px 12px",
                      marginBottom: 10,
                      marginLeft: message.sender === "user" ? "auto" : 0,
                      borderRadius: bubble.borderRadius,
                      background: bubble.background,
                      color: bubble.text,
                    }}
                  >
                    {message.text}
                    {configs.messages.timestamps.enabled ? (
                      <div style={{ fontSize: 11, opacity: 0.62, marginTop: 4 }}>
                        {formatTime(
                          message.createdAt,
                          configs.messages.timestamps.format,
                        )}
                      </div>
                    ) : null}
                  </div>
                );
              })}
              {sending && configs.messages.typing.enabled ? (
                <div
                  className="interact-ai-message bot"
                  style={{
                    maxWidth: "85%",
                    padding: "10px 12px",
                    marginBottom: 10,
                    borderRadius: configs.messages.agent.borderRadius,
                    background: configs.messages.agent.background,
                    color: configs.messages.agent.text,
                  }}
                >
                  {configs.messages.typing.style === "text" ? (
                    configs.messages.typing.text
                  ) : (
                    <span
                      style={{
                        display: "inline-flex",
                        alignItems: "center",
                        gap: 4,
                        minHeight: 18,
                      }}
                    >
                      {[0, 1, 2].map((index) => (
                        <span
                          key={index}
                          style={{
                            width: 6,
                            height: 6,
                            borderRadius: "50%",
                            background: "currentColor",
                            opacity: 0.55,
                            animation: "interactAiPulse 1s infinite ease-in-out",
                            animationDelay: `${index * 0.15}s`,
                          }}
                        />
                      ))}
                    </span>
                  )}
                </div>
              ) : null}
            </div>

            {showSuggestions ? (
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  gap: 8,
                  padding: "0 12px 10px",
                }}
              >
                {DEFAULT_SUGGESTIONS.map((suggestion) => (
                  <button
                    key={suggestion}
                    type="button"
                    onClick={() => sendMessage(suggestion)}
                    style={{
                      border: `1px solid ${configs.appearance.colors.accent}`,
                      borderRadius: 999,
                      padding: "6px 10px",
                      fontSize: 12,
                      background: "#fff",
                      color: configs.appearance.colors.primary,
                      cursor: "pointer",
                    }}
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            ) : null}

            <form
              id="interact-ai-form"
              onSubmit={handleSubmit}
              style={{
                display: "flex",
                gap: 8,
                padding: 12,
                borderTop: "1px solid #eee",
              }}
            >
              <input
                id="interact-ai-input"
                ref={inputRef}
                type="text"
                placeholder="Ask a question..."
                autoComplete="off"
                required
                value={input}
                disabled={sending}
                onChange={(event) => setInput(event.target.value)}
                style={{
                  flex: 1,
                  minWidth: 0,
                  padding: 10,
                  border: "1px solid #ccc",
                  borderRadius: 8,
                }}
              />
              <button
                type="submit"
                disabled={sending}
                style={{
                  padding: "10px 14px",
                  border: "none",
                  borderRadius: 8,
                  background: configs.appearance.colors.accent,
                  color: "white",
                  cursor: "pointer",
                }}
              >
                Send
              </button>
            </form>
          </section>
        ) : null}

        {!open ? (
          <button
            id="interact-ai-toggle"
            type="button"
            aria-label="Open chat"
            onClick={openWidget}
            style={{
              position: "relative",
              right: "auto",
              bottom: "auto",
              border: "none",
              borderRadius: 28,
              padding: "15px 22px",
              background: configs.appearance.colors.accent,
              color: "white",
              fontSize: 15,
              cursor: "pointer",
              boxShadow: "0 4px 16px #0003",
            }}
          >
            Chat with us
          </button>
        ) : null}
      </div>
    </div>
  );
}
