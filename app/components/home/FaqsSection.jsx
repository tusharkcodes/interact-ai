/**
 * FAQs block under the stats grid.
 * Content can grow later (accordion, links, etc.).
 */
export function FaqsSection({
  heading = "FAQS",
  emptyMessage = "FAQs will appear here once you add knowledge base content.",
}) {
  return (
    <s-section heading={heading}>
      <s-paragraph color="subdued">{emptyMessage}</s-paragraph>
    </s-section>
  );
}
