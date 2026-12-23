import { SettingsSection } from "./SettingsSection";
import styles from "./customization.module.css";

export function MessagesSettings({ configs, onChange }) {
  const messages = configs.messages;

  return (
    <s-section heading="Messages">
      <s-paragraph color="subdued">
        Style shopper and assistant bubbles, timestamps, and the typing
        indicator. Sample messages in the preview update instantly.
      </s-paragraph>

      <div className={styles.sectionList}>
        <SettingsSection icon="person" title="User message" defaultOpen>
          <s-color-field
            label="Bubble background"
            value={messages.user.background}
            onInput={(event) =>
              onChange("messages.user.background", event.currentTarget.value)
            }
          />
          <s-color-field
            label="Text color"
            value={messages.user.text}
            onInput={(event) =>
              onChange("messages.user.text", event.currentTarget.value)
            }
          />
          <s-number-field
            label="Bubble radius"
            min={0}
            max={28}
            suffix="px"
            value={String(messages.user.borderRadius)}
            onInput={(event) =>
              onChange(
                "messages.user.borderRadius",
                Number(event.currentTarget.value) || 0,
              )
            }
          />
        </SettingsSection>

        <SettingsSection icon="chat" title="Agent message">
          <s-color-field
            label="Bubble background"
            value={messages.agent.background}
            onInput={(event) =>
              onChange("messages.agent.background", event.currentTarget.value)
            }
          />
          <s-color-field
            label="Text color"
            value={messages.agent.text}
            onInput={(event) =>
              onChange("messages.agent.text", event.currentTarget.value)
            }
          />
          <s-number-field
            label="Bubble radius"
            min={0}
            max={28}
            suffix="px"
            value={String(messages.agent.borderRadius)}
            onInput={(event) =>
              onChange(
                "messages.agent.borderRadius",
                Number(event.currentTarget.value) || 0,
              )
            }
          />
        </SettingsSection>

        <SettingsSection icon="clock" title="Timestamps">
          <s-switch
            label="Show timestamps"
            checked={Boolean(messages.timestamps.enabled)}
            onChange={(event) =>
              onChange(
                "messages.timestamps.enabled",
                Boolean(event.currentTarget.checked),
              )
            }
          />
          <s-select
            label="Time format"
            value={messages.timestamps.format}
            onChange={(event) =>
              onChange("messages.timestamps.format", event.currentTarget.value)
            }
          >
            <s-option value="12h">12-hour</s-option>
            <s-option value="24h">24-hour</s-option>
          </s-select>
        </SettingsSection>

        <SettingsSection icon="chat-new" title="Typing indicator">
          <s-switch
            label="Show typing indicator"
            checked={Boolean(messages.typing.enabled)}
            onChange={(event) =>
              onChange(
                "messages.typing.enabled",
                Boolean(event.currentTarget.checked),
              )
            }
          />
          <s-select
            label="Indicator style"
            value={messages.typing.style}
            onChange={(event) =>
              onChange("messages.typing.style", event.currentTarget.value)
            }
          >
            <s-option value="dots">Animated dots</s-option>
            <s-option value="text">Text</s-option>
          </s-select>
          <s-text-field
            label="Typing text"
            value={messages.typing.text}
            onInput={(event) =>
              onChange("messages.typing.text", event.currentTarget.value)
            }
          />
        </SettingsSection>
      </div>
    </s-section>
  );
}
