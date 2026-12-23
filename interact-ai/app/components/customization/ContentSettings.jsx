import { SettingsSection } from "./SettingsSection";

export function ContentSettings({ configs, onChange }) {
  const content = configs.content;

  return (
    <s-section heading="Content">
      <s-paragraph color="subdued">
        Control the welcome message inside the open chat and whether suggestion
        chips appear above the composer. The preview updates as you edit.
      </s-paragraph>

      <s-stack direction="block" gap="base">
        <SettingsSection icon="chat" title="Welcome message" defaultOpen>
          <s-switch
            label="Show welcome message"
            checked={Boolean(content.welcomeMessage.enabled)}
            onChange={(event) =>
              onChange(
                "content.welcomeMessage.enabled",
                Boolean(event.currentTarget.checked),
              )
            }
          />
          <s-text-area
            label="Welcome message"
            value={content.welcomeMessage.text}
            rows={3}
            onInput={(event) =>
              onChange("content.welcomeMessage.text", event.currentTarget.value)
            }
          />
        </SettingsSection>

        <SettingsSection icon="chat-new" title="Suggestions">
          <s-switch
            label="Show suggestions"
            checked={Boolean(content.suggestions.enabled)}
            onChange={(event) =>
              onChange(
                "content.suggestions.enabled",
                Boolean(event.currentTarget.checked),
              )
            }
          />
        </SettingsSection>
      </s-stack>
    </s-section>
  );
}
