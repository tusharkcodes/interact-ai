import { useEffect, useRef, useState } from "react";
import styles from "./customization.module.css";

function formatPreviewTime(format) {
  const now = new Date();
  return now.toLocaleTimeString([], {
    hour: "numeric",
    minute: "2-digit",
    hour12: format !== "24h",
  });
}

export function WidgetPreview({ configs }) {
  const { appearance, messages } = configs;
  const isLeft = appearance.position.placement === "bottom-left";
  const timeLabel = formatPreviewTime(messages.timestamps.format);
  const stageRef = useRef(null);
  const [scale, setScale] = useState(1);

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

  return (
    <s-section heading="Live preview">
      <div className={styles.previewWrap}>
        {/* <s-paragraph color="subdued">
          Admin mock of the storefront chat widget. Changes appear here as you
          edit.
        </s-paragraph> */}
        <div className={styles.previewStage} ref={stageRef}>
          {/* <div className={styles.previewHint}>Storefront widget</div> */}
          <div
            className={styles.widget}
            style={{
              width: `${appearance.dimensions.width}px`,
              height: `${appearance.dimensions.height}px`,
              borderRadius: `${appearance.dimensions.borderRadius}px`,
              background: appearance.colors.background,
              color: appearance.colors.primary,
              fontFamily: appearance.typography.fontFamily,
              fontSize: `${appearance.typography.fontSize}px`,
              fontWeight: appearance.typography.fontWeight,
              bottom: `${appearance.position.offsetY}px`,
              left: isLeft ? `${appearance.position.offsetX}px` : "auto",
              right: isLeft ? "auto" : `${appearance.position.offsetX}px`,
              transform: `scale(${scale})`,
              transformOrigin: isLeft ? "bottom left" : "bottom right",
            }}
          >
            <div
              className={styles.header}
              style={{
                background: appearance.colors.headerBackground,
                color: appearance.colors.headerText,
              }}
            >
              <div className={styles.headerText}>
                <div className={styles.headerTitle}>{appearance.header.title}</div>
                {appearance.header.subtitle ? (
                  <div className={styles.headerSubtitle}>
                    {appearance.header.subtitle}
                  </div>
                ) : null}
              </div>
              {appearance.header.showClose ? (
                <span className={styles.closeButton}>×</span>
              ) : null}
            </div>

            <div className={styles.thread}>
              <div className={`${styles.row} ${styles.rowAgent}`}>
                <div
                  className={styles.bubble}
                  style={{
                    background: messages.agent.background,
                    color: messages.agent.text,
                    borderRadius: `${messages.agent.borderRadius}px`,
                  }}
                >
                  Hi! How can I help you today?
                </div>
                {messages.timestamps.enabled ? (
                  <div className={styles.timestamp}>{timeLabel}</div>
                ) : null}
              </div>

              <div className={`${styles.row} ${styles.rowUser}`}>
                <div
                  className={styles.bubble}
                  style={{
                    background: messages.user.background,
                    color: messages.user.text,
                    borderRadius: `${messages.user.borderRadius}px`,
                  }}
                >
                  Do you have this in stock?
                </div>
                {messages.timestamps.enabled ? (
                  <div className={styles.timestamp}>{timeLabel}</div>
                ) : null}
              </div>

              {messages.typing.enabled ? (
                <div className={`${styles.row} ${styles.rowAgent}`}>
                  <div
                    className={styles.bubble}
                    style={{
                      background: messages.agent.background,
                      color: messages.agent.text,
                      borderRadius: `${messages.agent.borderRadius}px`,
                    }}
                  >
                    {messages.typing.style === "text" ? (
                      messages.typing.text
                    ) : (
                      <span className={styles.typing}>
                        <span className={styles.dot} />
                        <span className={styles.dot} />
                        <span className={styles.dot} />
                      </span>
                    )}
                  </div>
                </div>
              ) : null}
            </div>

            <div className={styles.composer}>
              <div className={styles.input}>Ask a question...</div>
              <button
                type="button"
                className={styles.send}
                style={{ background: appearance.colors.accent }}
                aria-label="Send"
              >
                →
              </button>
            </div>
          </div>
        </div>
      </div>
    </s-section>
  );
}
