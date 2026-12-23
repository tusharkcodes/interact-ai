import { SettingsSection } from "./SettingsSection";
import styles from "./customization.module.css";

export function AppearanceSettings({ configs, onChange }) {
  const appearance = configs.appearance;

  return (
    <s-section heading="Appearance">
      <s-paragraph color="subdued">
        Change colors, type, size, position, and header. The preview on the
        right updates as you edit.
      </s-paragraph>

      <div className={styles.sectionList}>
        <SettingsSection icon="color" title="Colors & theme" defaultOpen>
          <s-select
            label="Theme"
            value={appearance.colors.theme}
            onChange={(event) =>
              onChange("appearance.colors.theme", event.currentTarget.value)
            }
          >
            <s-option value="light">Light</s-option>
            <s-option value="dark">Dark</s-option>
            <s-option value="custom">Custom</s-option>
          </s-select>
          <s-color-field
            label="Primary color"
            value={appearance.colors.primary}
            onInput={(event) =>
              onChange("appearance.colors.primary", event.currentTarget.value)
            }
          />
          <s-color-field
            label="Widget background"
            value={appearance.colors.background}
            onInput={(event) =>
              onChange("appearance.colors.background", event.currentTarget.value)
            }
          />
          <s-color-field
            label="Header background"
            value={appearance.colors.headerBackground}
            onInput={(event) =>
              onChange(
                "appearance.colors.headerBackground",
                event.currentTarget.value,
              )
            }
          />
          <s-color-field
            label="Header text"
            value={appearance.colors.headerText}
            onInput={(event) =>
              onChange("appearance.colors.headerText", event.currentTarget.value)
            }
          />
          <s-color-field
            label="Accent color"
            value={appearance.colors.accent}
            onInput={(event) =>
              onChange("appearance.colors.accent", event.currentTarget.value)
            }
          />
        </SettingsSection>

        <SettingsSection icon="text-font" title="Typography">
          <s-select
            label="Font family"
            value={appearance.typography.fontFamily}
            onChange={(event) =>
              onChange(
                "appearance.typography.fontFamily",
                event.currentTarget.value,
              )
            }
          >
            <s-option value="Inter, sans-serif">Inter</s-option>
            <s-option value="Georgia, serif">Georgia</s-option>
            <s-option value="Arial, sans-serif">Arial</s-option>
            <s-option value="Verdana, sans-serif">Verdana</s-option>
          </s-select>
          <s-number-field
            label="Font size"
            min={12}
            max={20}
            suffix="px"
            value={String(appearance.typography.fontSize)}
            onInput={(event) =>
              onChange(
                "appearance.typography.fontSize",
                Number(event.currentTarget.value) || 14,
              )
            }
          />
          <s-select
            label="Font weight"
            value={appearance.typography.fontWeight}
            onChange={(event) =>
              onChange(
                "appearance.typography.fontWeight",
                event.currentTarget.value,
              )
            }
          >
            <s-option value="400">Regular</s-option>
            <s-option value="500">Medium</s-option>
            <s-option value="600">Semibold</s-option>
            <s-option value="700">Bold</s-option>
          </s-select>
        </SettingsSection>

        <SettingsSection icon="measurement-size" title="Widget dimensions">
          <s-number-field
            label="Width"
            min={280}
            max={480}
            suffix="px"
            value={String(appearance.dimensions.width)}
            onInput={(event) =>
              onChange(
                "appearance.dimensions.width",
                Number(event.currentTarget.value) || 360,
              )
            }
          />
          <s-number-field
            label="Height"
            min={360}
            max={720}
            suffix="px"
            value={String(appearance.dimensions.height)}
            onInput={(event) =>
              onChange(
                "appearance.dimensions.height",
                Number(event.currentTarget.value) || 520,
              )
            }
          />
          <s-number-field
            label="Corner radius"
            min={0}
            max={32}
            suffix="px"
            value={String(appearance.dimensions.borderRadius)}
            onInput={(event) =>
              onChange(
                "appearance.dimensions.borderRadius",
                Number(event.currentTarget.value) || 0,
              )
            }
          />
        </SettingsSection>

        <SettingsSection icon="location" title="Position & layout">
          <s-select
            label="Placement"
            value={appearance.position.placement}
            onChange={(event) =>
              onChange(
                "appearance.position.placement",
                event.currentTarget.value,
              )
            }
          >
            <s-option value="bottom-right">Bottom right</s-option>
            <s-option value="bottom-left">Bottom left</s-option>
          </s-select>
          <s-number-field
            label="Horizontal offset"
            min={0}
            max={80}
            suffix="px"
            value={String(appearance.position.offsetX)}
            onInput={(event) =>
              onChange(
                "appearance.position.offsetX",
                Number(event.currentTarget.value) || 0,
              )
            }
          />
          <s-number-field
            label="Vertical offset"
            min={0}
            max={80}
            suffix="px"
            value={String(appearance.position.offsetY)}
            onInput={(event) =>
              onChange(
                "appearance.position.offsetY",
                Number(event.currentTarget.value) || 0,
              )
            }
          />
        </SettingsSection>

        <SettingsSection icon="layout-header" title="Header & branding">
          <s-text-field
            label="Header title"
            value={appearance.header.title}
            onInput={(event) =>
              onChange("appearance.header.title", event.currentTarget.value)
            }
          />
          <s-text-field
            label="Header subtitle"
            value={appearance.header.subtitle}
            onInput={(event) =>
              onChange("appearance.header.subtitle", event.currentTarget.value)
            }
          />
          <s-switch
            label="Show close button"
            checked={Boolean(appearance.header.showClose)}
            onChange={(event) =>
              onChange(
                "appearance.header.showClose",
                Boolean(event.currentTarget.checked),
              )
            }
          />
        </SettingsSection>
      </div>
    </s-section>
  );
}
