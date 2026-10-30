import { OverviewStats } from "./OverviewStats";
import { AgentList } from "./AgentList";

/**
 * Overview tab: counts + vertical agent list.
 */
export function AgentHome({
  totalAgents,
  conversationsUsed,
  conversationsRemaining,
  agents,
}) {
  return (
    <s-stack direction="block" gap="large">
      <OverviewStats
        totalAgents={totalAgents}
        conversationsUsed={conversationsUsed}
        conversationsRemaining={conversationsRemaining}
      />
      <AgentList agents={agents} />
    </s-stack>
  );
}
