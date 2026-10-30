/**
 * Top welcome card on the Home dashboard.
 */
export function WelcomeBanner({
  title = "Welcome to Interact AI",
  description = "Manage your AI shopping assistant, knowledge sources, and storefront chat experience from one place.",
  widgetEnabled = true,
}) {
  return (
    <s-section>
      <s-stack direction="block" gap="base">
        <s-heading>{title}</s-heading>
        <s-paragraph>{description}</s-paragraph>
        <s-stack direction="inline" gap="small">
          <s-badge tone={widgetEnabled ? "success" : "critical"}>
            {widgetEnabled
              ? "Widget enabled in settings"
              : "Widget disabled in settings"}
          </s-badge>
          <s-badge tone="info">Development</s-badge>
        </s-stack>
      </s-stack>
    </s-section>
  );
}
