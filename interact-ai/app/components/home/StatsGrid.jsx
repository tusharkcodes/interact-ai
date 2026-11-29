import { StatCard } from "./StatCard";

const DEFAULT_STATS = [
  { id: "resolved", icon: "chat", label: "Resolved Query", value: "—" },
  { id: "buys", icon: "cart", label: "Product Buys", value: "—" },
  { id: "agents", icon: "person", label: "Total Agents", value: "—" },
  { id: "conversations", icon: "email", label: "Conversations", value: "—" },
];

export function StatsGrid({ stats = DEFAULT_STATS }) {
  const safeStats = Array.isArray(stats) ? stats : DEFAULT_STATS;

  return (
    <s-grid
      gridTemplateColumns="repeat(2, minmax(0, 1fr))"
      gap="base"
    >
      {safeStats.map((stat) => (
        <s-grid-item key={stat.id}>
          <StatCard
            icon={stat.icon}
            label={stat.label}
            value={stat.value}
          />
        </s-grid-item>
      ))}
    </s-grid>
  );
}