/**
 * One agent row: name + knowledge bases + tools (horizontal chips).
 */
export function AgentListItem({ agent }) {
  const knowledgeBases = agent.knowledgeBases ?? [];
  const tools = agent.tools ?? [];

  return (
    <s-box padding="base" border="base" borderRadius="base" background="base">
      <s-stack direction="block" gap="base">
        <s-heading>{agent.name}</s-heading>

        <s-stack direction="block" gap="small">
          <s-text>Knowledge base</s-text>
          <s-stack direction="inline" gap="small">
            {knowledgeBases.length === 0 ? (
              <s-badge>None</s-badge>
            ) : (
              knowledgeBases.map((kb) => (
                <s-badge key={kb} tone="info">
                  {kb}
                </s-badge>
              ))
            )}
          </s-stack>
        </s-stack>

        <s-stack direction="block" gap="small">
          <s-text>Tools</s-text>
          <s-stack direction="inline" gap="small">
            {tools.length === 0 ? (
              <s-badge>None</s-badge>
            ) : (
              tools.map((tool) => (
                <s-badge key={tool} tone="success">
                  {tool}
                </s-badge>
              ))
            )}
          </s-stack>
        </s-stack>
      </s-stack>
    </s-box>
  );
}
