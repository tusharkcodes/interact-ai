const TABS = [
  { id: "overview", label: "Overview" },
  { id: "knowledgebase", label: "Knowledge Base" },
  { id: "agents", label: "Agents" },
  { id: "tools", label: "Tools" },
  { id: "playground", label: "Playgrounds" },
];

/**
 * Horizontal tab bar for the Agents workspace.
 */
export function AgentsTabNav({ activeTab, onChange }) {
  return (
    <s-section>
      <s-stack direction="inline" gap="small">
        {TABS.map((tab) => (
          <s-button
            key={tab.id}
            variant={activeTab === tab.id ? "primary" : "tertiary"}
            onClick={() => onChange(tab.id)}
          >
            {tab.label}
          </s-button>
        ))}
      </s-stack>
    </s-section>
  );
}
