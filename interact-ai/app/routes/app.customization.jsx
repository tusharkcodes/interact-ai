export default function CustomizationPage() {
  return (
    <s-page heading="Customization">
      <s-section heading="Widget customization">
        <s-paragraph>
          Customize how your AI chat and voice widgets look and behave on the
          storefront. Settings you add here can control titles, colors, and
          other merchant-facing options.
        </s-paragraph>
      </s-section>
      <s-section slot="aside" heading="Tips">
        <s-unordered-list>
          <s-list-item>
            Changes here should sync with your theme app extension block
            settings where possible.
          </s-list-item>
          <s-list-item>
            Keep Chat and Voice customization independent so merchants can
            enable only what they need.
          </s-list-item>
        </s-unordered-list>
      </s-section>
    </s-page>
  );
}
