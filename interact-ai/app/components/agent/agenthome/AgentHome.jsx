import { useCallback, useState } from "react";
import { OverviewStats } from "./OverviewStats";
import { AgentList } from "./AgentList";

/**
 * Overview tab: counts + vertical agent list loaded from the API.
 */
export function AgentHome({
  conversationsUsed,
  conversationsRemaining,
  onAgentsLoaded,
}) {
  const [totalAgents, setTotalAgents] = useState(0);

  const handleAgentsLoaded = useCallback(
    (agents) => {
      setTotalAgents(agents.length);
      onAgentsLoaded?.(agents);
    },
    [onAgentsLoaded],
  );

  return (
    <s-stack direction="block" gap="large">
      <OverviewStats
        totalAgents={totalAgents}
        conversationsUsed={conversationsUsed}
        conversationsRemaining={conversationsRemaining}
      />
      <AgentList onLoaded={handleAgentsLoaded} />
    </s-stack>
  );
}
