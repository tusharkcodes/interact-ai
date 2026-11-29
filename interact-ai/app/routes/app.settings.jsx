export default function SettingsPage() {
  return (
    <s-page heading="Settings">
      <s-section heading="App settings">
        <s-paragraph>
          Manage general app settings for Interact AI, including account
          preferences and integration options.
        </s-paragraph>
      </s-section>
      <s-section slot="aside" heading="Resources">
        <s-unordered-list>
          <s-list-item>
            <s-link
              href="https://shopify.dev/docs/apps/design-guidelines/navigation#app-nav"
              target="_blank"
            >
              App nav best practices
            </s-link>
          </s-list-item>
        </s-unordered-list>
      </s-section>
    </s-page>
  );
}
