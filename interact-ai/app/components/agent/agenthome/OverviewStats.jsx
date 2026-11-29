/**
 * Top metrics for the Agents overview.
 */
export function OverviewStats({
  totalAgents = 0,
  conversationsUsed = 0,
  conversationsRemaining = 0,
}) {
  const cards = [
    { id: "total", label: "Total agents created", value: totalAgents },
    { id: "used", label: "Conversations used", value: conversationsUsed },
    {
      id: "remaining",
      label: "Conversations remaining",
      value: conversationsRemaining,
    },
  ];

  return (
    <s-grid
      gridTemplateColumns="repeat(3, minmax(0, 1fr))"
      gap="base"
    >
      {cards.map((card) => (
        <s-grid-item key={card.id}>
          <s-box
            padding="base"
            border="base"
            borderRadius="base"
            background="base"
          >
            <s-stack direction="block" gap="small">
              <s-heading>{card.value}</s-heading>
              <s-text>{card.label}</s-text>
            </s-stack>
          </s-box>
        </s-grid-item>
      ))}
    </s-grid>
  );
}
