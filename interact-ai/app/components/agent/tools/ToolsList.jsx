/**
 * List of created tools.
 */
export function ToolsList({ tools = [] }) {
  if (tools.length === 0) {
    return (
      <s-section heading="Your tools">
        <s-paragraph color="subdued">
          No tools yet. Create one above.
        </s-paragraph>
      </s-section>
    );
  }

  return (
    <s-section heading="Your tools">
      <s-stack direction="block" gap="base">
        {tools.map((tool) => (
          <s-box
            key={tool.id}
            padding="base"
            border="base"
            borderRadius="base"
          >
            <s-stack direction="block" gap="small">
              <s-heading>{tool.name}</s-heading>
              <s-badge>{tool.type}</s-badge>
              <s-paragraph>
                {tool.description || "No description provided."}
              </s-paragraph>
            </s-stack>
          </s-box>
        ))}
      </s-stack>
    </s-section>
  );
}
