import { useEffect, useRef, useState } from "react";
import { DEFAULT_SUGGESTIONS } from "./defaults";

const ANIMATION_MS = 240;

const PREVIEW_KEYFRAMES = `
@keyframes interactPreviewPulse {
  0%, 80%, 100% { transform: translateY(0); opacity: 0.4; }
  40% { transform: translateY(-3px); opacity: 1; }
}
@keyframes interactPreviewFadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
@keyframes interactPreviewFadeOut {
  from { opacity: 1; }
  to { opacity: 0; }
}
@keyframes interactPreviewSlideIn {
  from { opacity: 0; transform: translateY(24px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes interactPreviewSlideOut {
  from { opacity: 1; transform: translateY(0); }
  to { opacity: 0; transform: translateY(24px); }
}
@keyframes interactPreviewScaleIn {
  from { opacity: 0; transform: scale(0.86); }
  to { opacity: 1; transform: scale(1); }
}
@keyframes interactPreviewScaleOut {
  from { opacity: 1; transform: scale(1); }
  to { opacity: 0; transform: scale(0.86); }
}
`;

function formatPreviewTime(format) {
  const now = new Date();
  return now.toLocaleTimeString([], {
    hour: "numeric",
    minute: "2-digit",
    hour12: format !== "24h",
  });
}

function animationStyle(kind, style) {
  if (!style || style === "none") return undefined;
  const suffix = kind === "open" ? "In" : "Out";
  const label = `${style[0].toUpperCase()}${style.slice(1)}`;
  if (!["Fade", "Slide", "Scale"].includes(label)) return undefined;
  return `interactPreview${label}${suffix} 240ms ease${kind === "close" ? " forwards" : ""}`;
}

export function WidgetPreview({ configs, activeTab }) {
  const { appearance, messages } = configs;
  const behavior = configs.behavior || {};
  const content = configs.content || {};
  const animation = behavior.animation || { open: "slide", close: "slide" };
  const welcomePopup = behavior.welcomePopup || { enabled: false, text: "" };
  const welcomeMessage = content.welcomeMessage || {
    enabled: true,
    text: "Hi! How can I help you today?",
  };
  const suggestions = content.suggestions || { enabled: false };
  const isLeft = appearance.position.placement === "bottom-left";
  const timeLabel = formatPreviewTime(messages.timestamps.format);
  const stageRef = useRef(null);
  const closeTimerRef = useRef(null);
  const [scale, setScale] = useState(1);
  const [open, setOpen] = useState(activeTab !== "behavior");
  const [panelMounted, setPanelMounted] = useState(activeTab !== "behavior");
  const [motion, setMotion] = useState("");

  useEffect(() => {
    const stage = stageRef.current;
    if (!stage) return undefined;

    function updateScale() {
      const padding = 28;
      const nextScale = Math.min(
        1,
        (stage.clientWidth - padding) / appearance.dimensions.width,
        (stage.clientHeight - padding) / appearance.dimensions.height,
      );
      setScale(Number.isFinite(nextScale) && nextScale > 0 ? nextScale : 1);
    }

    updateScale();
    const observer = new ResizeObserver(updateScale);
    observer.observe(stage);
    return () => observer.disconnect();
  }, [appearance.dimensions.height, appearance.dimensions.width]);

  useEffect(() => {
    if (closeTimerRef.current) {
      clearTimeout(closeTimerRef.current);
      closeTimerRef.current = null;
    }
    const shouldOpen = activeTab !== "behavior";
    setOpen(shouldOpen);
    setPanelMounted(shouldOpen);
    setMotion("");
  }, [activeTab]);

  useEffect(() => {
    return () => {
      if (closeTimerRef.current) clearTimeout(closeTimerRef.current);
    };
  }, []);

  function openWidget() {
    if (closeTimerRef.current) {
      clearTimeout(closeTimerRef.current);
      closeTimerRef.current = null;
    }
    setPanelMounted(true);
    setOpen(true);
    setMotion(animation.open && animation.open !== "none" ? `open-${animation.open}` : "");
  }

  function closeWidget() {
    if (!open && !panelMounted) return;
    setOpen(false);
    if (!animation.close || animation.close === "none") {
      setPanelMounted(false);
      setMotion("");
      return;
    }
    setMotion(`close-${animation.close}`);
    closeTimerRef.current = setTimeout(() => {
      setPanelMounted(false);
      setMotion("");
      closeTimerRef.current = null;
    }, ANIMATION_MS);
  }

  const previewInteractive = activeTab === "behavior";
  const showLauncher = previewInteractive && !open;
  const showPopup =
    showLauncher && welcomePopup.enabled && String(welcomePopup.text || "").trim();
  const showPanel = previewInteractive ? panelMounted : true;
  const widgetAnimation =
    previewInteractive && motion
      ? animationStyle(motion.startsWith("open") ? "open" : "close", motion.split("-")[1])
      : undefined;

  return (
    <s-section heading="Live preview">
      <style>{PREVIEW_KEYFRAMES}</style>
      <div
        ref={stageRef}
        style={{
          position: "relative",
          height: "min(72vh, 680px)",
          border: "1px solid #e3e3e3",
          borderRadius: "16px",
          background: "linear-gradient(180deg, #f6f6f7 0%, #ececed 100%)",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            position: "absolute",
            display: "flex",
            flexDirection: "column",
            gap: "10px",
            bottom: `${appearance.position.offsetY}px`,
            left: isLeft ? `${appearance.position.offsetX}px` : "auto",
            right: isLeft ? "auto" : `${appearance.position.offsetX}px`,
            transform: `scale(${scale})`,
            transformOrigin: isLeft ? "bottom left" : "bottom right",
            alignItems: isLeft ? "flex-start" : "flex-end",
          }}
        >
          {showPopup ? (
            <div
              style={{
                maxWidth: "220px",
                padding: "10px 12px",
                borderRadius: "14px",
                boxShadow: "0 10px 24px rgba(17, 17, 17, 0.14)",
                lineHeight: 1.4,
                fontSize: "13px",
                background: appearance.colors.background,
                color: appearance.colors.primary,
                fontFamily: appearance.typography.fontFamily,
              }}
            >
              {welcomePopup.text}
            </div>
          ) : null}

          {showPanel ? (
            <div
              style={{
                position: "relative",
                display: "flex",
                flexDirection: "column",
                overflow: "hidden",
                boxShadow: "0 12px 32px rgba(17, 17, 17, 0.16)",
                width: `${appearance.dimensions.width}px`,
                height: `${appearance.dimensions.height}px`,
                borderRadius: `${appearance.dimensions.borderRadius}px`,
                background: appearance.colors.background,
                color: appearance.colors.primary,
                fontFamily: appearance.typography.fontFamily,
                fontSize: `${appearance.typography.fontSize}px`,
                fontWeight: appearance.typography.fontWeight,
                animation: widgetAnimation,
              }}
            >
              <div
                style={{
                  display: "flex",
                  alignItems: "flex-start",
                  justifyContent: "space-between",
                  gap: "12px",
                  padding: "14px 16px",
                  borderBottom: "1px solid rgba(17, 17, 17, 0.08)",
                  background: appearance.colors.headerBackground,
                  color: appearance.colors.headerText,
                }}
              >
                <div style={{ display: "flex", flexDirection: "column", gap: "2px" }}>
                  <div style={{ fontSize: "15px", fontWeight: 650 }}>
                    {appearance.header.title}
                  </div>
                  {appearance.header.subtitle ? (
                    <div style={{ fontSize: "12px", opacity: 0.72 }}>
                      {appearance.header.subtitle}
                    </div>
                  ) : null}
                </div>
                {appearance.header.showClose ? (
                  previewInteractive ? (
                    <button
                      type="button"
                      aria-label="Close chat"
                      onClick={closeWidget}
                      style={{
                        border: 0,
                        background: "transparent",
                        fontSize: "20px",
                        lineHeight: 1,
                        cursor: "pointer",
                        color: "inherit",
                      }}
                    >
                      ×
                    </button>
                  ) : (
                    <span
                      style={{
                        border: 0,
                        background: "transparent",
                        fontSize: "20px",
                        lineHeight: 1,
                        color: "inherit",
                      }}
                    >
                      ×
                    </span>
                  )
                ) : null}
              </div>

              <div
                style={{
                  flex: 1,
                  display: "flex",
                  flexDirection: "column",
                  gap: "10px",
                  padding: "16px",
                  overflow: "auto",
                }}
              >
                {welcomeMessage.enabled &&
                String(welcomeMessage.text || "").trim() ? (
                  <div
                    style={{
                      display: "flex",
                      flexDirection: "column",
                      gap: "4px",
                      maxWidth: "82%",
                      alignSelf: "flex-start",
                      alignItems: "flex-start",
                    }}
                  >
                    <div
                      style={{
                        padding: "10px 12px",
                        lineHeight: 1.4,
                        background: messages.agent.background,
                        color: messages.agent.text,
                        borderRadius: `${messages.agent.borderRadius}px`,
                      }}
                    >
                      {welcomeMessage.text}
                    </div>
                    {messages.timestamps.enabled ? (
                      <div style={{ fontSize: "11px", opacity: 0.62 }}>{timeLabel}</div>
                    ) : null}
                  </div>
                ) : null}

                <div
                  style={{
                    display: "flex",
                    flexDirection: "column",
                    gap: "4px",
                    maxWidth: "82%",
                    alignSelf: "flex-end",
                    alignItems: "flex-end",
                  }}
                >
                  <div
                    style={{
                      padding: "10px 12px",
                      lineHeight: 1.4,
                      background: messages.user.background,
                      color: messages.user.text,
                      borderRadius: `${messages.user.borderRadius}px`,
                    }}
                  >
                    Do you have this in stock?
                  </div>
                  {messages.timestamps.enabled ? (
                    <div style={{ fontSize: "11px", opacity: 0.62 }}>{timeLabel}</div>
                  ) : null}
                </div>

                {messages.typing.enabled ? (
                  <div
                    style={{
                      display: "flex",
                      flexDirection: "column",
                      gap: "4px",
                      maxWidth: "82%",
                      alignSelf: "flex-start",
                      alignItems: "flex-start",
                    }}
                  >
                    <div
                      style={{
                        padding: "10px 12px",
                        lineHeight: 1.4,
                        background: messages.agent.background,
                        color: messages.agent.text,
                        borderRadius: `${messages.agent.borderRadius}px`,
                      }}
                    >
                      {messages.typing.style === "text" ? (
                        messages.typing.text
                      ) : (
                        <span
                          style={{
                            display: "inline-flex",
                            alignItems: "center",
                            gap: "4px",
                            minHeight: "18px",
                          }}
                        >
                          {[0, 1, 2].map((index) => (
                            <span
                              key={index}
                              style={{
                                width: "6px",
                                height: "6px",
                                borderRadius: "50%",
                                background: "currentColor",
                                opacity: 0.55,
                                animation: "interactPreviewPulse 1s infinite ease-in-out",
                                animationDelay: `${index * 0.15}s`,
                              }}
                            />
                          ))}
                        </span>
                      )}
                    </div>
                  </div>
                ) : null}
              </div>

              {suggestions.enabled ? (
                <div
                  style={{
                    display: "flex",
                    flexWrap: "wrap",
                    gap: "8px",
                    padding: "0 12px 10px",
                  }}
                >
                  {DEFAULT_SUGGESTIONS.map((suggestion) => (
                    <span
                      key={suggestion}
                      style={{
                        border: `1px solid ${appearance.colors.accent}`,
                        borderRadius: "999px",
                        padding: "6px 10px",
                        fontSize: "12px",
                        background: "#fff",
                        color: appearance.colors.primary,
                      }}
                    >
                      {suggestion}
                    </span>
                  ))}
                </div>
              ) : null}

              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "8px",
                  padding: "12px",
                  borderTop: "1px solid rgba(17, 17, 17, 0.08)",
                }}
              >
                <div
                  style={{
                    flex: 1,
                    height: "40px",
                    border: "1px solid rgba(17, 17, 17, 0.12)",
                    borderRadius: "999px",
                    padding: "0 14px",
                    background: "#fff",
                    display: "flex",
                    alignItems: "center",
                    color: "#6d7175",
                  }}
                >
                  Ask a question...
                </div>
                <button
                  type="button"
                  aria-label="Send"
                  style={{
                    width: "40px",
                    height: "40px",
                    border: 0,
                    borderRadius: "50%",
                    color: "#fff",
                    fontSize: "16px",
                    background: appearance.colors.accent,
                  }}
                >
                  →
                </button>
              </div>
            </div>
          ) : null}

          {showLauncher ? (
            <button
              type="button"
              aria-label="Open chat"
              onClick={openWidget}
              style={{
                width: "64px",
                height: "64px",
                border: 0,
                borderRadius: "50%",
                color: "#fff",
                fontSize: "13px",
                fontWeight: 650,
                cursor: "pointer",
                boxShadow: "0 10px 24px rgba(17, 17, 17, 0.18)",
                background: appearance.colors.accent,
              }}
            >
              Chat
            </button>
          ) : null}
        </div>
      </div>
    </s-section>
  );
}
