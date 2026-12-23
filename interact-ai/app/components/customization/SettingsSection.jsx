import { useState } from "react";

export function SettingsSection({
  icon,
  title,
  defaultOpen = false,
  children,
}) {
  const [open, setOpen] = useState(defaultOpen);

  return (
    <s-box border="base" borderRadius="base" background="base">
      <s-clickable
        padding="base"
        accessibilityLabel={title}
        onClick={() => setOpen((prev) => !prev)}
      >
        <s-stack
          direction="inline"
          gap="base"
          alignItems="center"
          justifyContent="space-between"
        >
          <s-stack direction="inline" gap="small" alignItems="center">
            <s-icon type={icon} />
            <s-text type="strong">{title}</s-text>
          </s-stack>
          <s-icon type={open ? "chevron-up" : "chevron-down"} />
        </s-stack>
      </s-clickable>
      {open ? (
        <s-box padding="base">
          <s-stack direction="block" gap="base">
            {children}
          </s-stack>
        </s-box>
      ) : null}
    </s-box>
  );
}
