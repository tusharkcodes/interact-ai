import { SettingsSection } from "./SettingsSection";

const ANIMATION_OPTIONS = [
  { value: "none", label: "None" },
  { value: "fade", label: "Fade" },
  { value: "slide", label: "Slide" },
  { value: "scale", label: "Scale" },
];

export function BehaviorSettings({ configs, onChange }) {
  const behavior = configs.behavior;

  return (
    <s-section heading="Behavior">
      <s-paragraph color="subdued">
        Choose how the widget opens and closes, and whether a welcome popup
        appears next to the closed launcher. Use the preview to click the
        launcher and close button.
      </s-paragraph>

      <s-stack direction="block" gap="base">
        <SettingsSection icon="chat-new" title="Open & close animation" defaultOpen>
          <s-select
            label="Open animation"
            value={behavior.animation.open}
            onChange={(event) =>
              onChange("behavior.animation.open", event.currentTarget.value)
            }
          >
            {ANIMATION_OPTIONS.map((option) => (
              <s-option key={option.value} value={option.value}>
                {option.label}
              </s-option>
            ))}
          </s-select>
          <s-select
            label="Close animation"
            value={behavior.animation.close}
            onChange={(event) =>
              onChange("behavior.animation.close", event.currentTarget.value)
            }
          >
            {ANIMATION_OPTIONS.map((option) => (
              <s-option key={option.value} value={option.value}>
                {option.label}
              </s-option>
            ))}
          </s-select>
        </SettingsSection>

        <SettingsSection icon="chat" title="Welcome message popup">
          <s-switch
            label="Show welcome popup"
            checked={Boolean(behavior.welcomePopup.enabled)}
            onChange={(event) =>
              onChange(
                "behavior.welcomePopup.enabled",
                Boolean(event.currentTarget.checked),
              )
            }
          />
          <s-text-field
            label="Popup message"
            value={behavior.welcomePopup.text}
            onInput={(event) =>
              onChange("behavior.welcomePopup.text", event.currentTarget.value)
            }
          />
        </SettingsSection>
      </s-stack>
    </s-section>
  );
}
