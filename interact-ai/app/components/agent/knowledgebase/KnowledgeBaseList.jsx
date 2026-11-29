/**
 * Saved knowledge bases.
 */
export function KnowledgeBaseList({ items = [] }) {
  if (items.length === 0) {
    return (
      <s-section heading="Your knowledge bases">
        <s-paragraph color="subdued">
          No knowledge bases yet. Create one above.
        </s-paragraph>
      </s-section>
    );
  }

  return (
    <s-section heading="Your knowledge bases">
      <s-stack direction="block" gap="base">
        {items.map((item) => (
          <s-box
            key={item.id}
            padding="base"
            border="base"
            borderRadius="base"
          >
            <s-stack direction="block" gap="small">
              <s-heading>{item.name}</s-heading>
              <s-text>Section: {item.section}</s-text>
              <s-text>File: {item.fileName}</s-text>
            </s-stack>
          </s-box>
        ))}
      </s-stack>
    </s-section>
  );
}
