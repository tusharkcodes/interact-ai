/**
 * Single metric card: icon + label (+ optional value).
 */
export function StatCard({ icon = "chart-vertical", label, value }) {
  return (
    <s-box
      padding="base"
      background="base"
      border="base"
      borderRadius="base"
    >
      <s-stack direction="inline" gap="base" alignItems="center">
        <s-box
          padding="small"
          background="subdued"
          borderRadius="base"
        >
          <s-icon type={icon} />
        </s-box>
        <s-stack direction="block" gap="none">
          {value != null && <s-heading>{value}</s-heading>}
          <s-text>{label}</s-text>
        </s-stack>
      </s-stack>
    </s-box>
  );
}
