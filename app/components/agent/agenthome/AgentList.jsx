import { AgentListItem } from "./AgentListItem";

/**
 * Vertical list of created agents.
 */
export function AgentList({ agents = [] }) {
  if (agents.length === 0) {
    return (
      <s-section heading="Created agents">
        <s-paragraph color="subdued">
          No agents yet. Create one from the Agents tab.
        </s-paragraph>
      </s-section>
    );
  }

  return (
    <s-section heading="Created agents">
      <s-stack direction="block" gap="base">
        {agents.map((agent) => (
          <AgentListItem key={agent.id} agent={agent} />
        ))}
      </s-stack>
    </s-section>
  );
}
