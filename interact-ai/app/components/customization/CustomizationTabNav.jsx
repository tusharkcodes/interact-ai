const TABS = [
  { id: "appearance", label: "Appearance" },
  { id: "messages", label: "Messages" },
  { id: "input-voice", label: "Input & Voice" },
  { id: "shopping", label: "Shopping" },
  { id: "behavior", label: "Behavior" },
  { id: "content", label: "Content" },
  { id: "advanced", label: "Advanced" },
];

export function CustomizationTabNav({ activeTab, onChange }) {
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

export { TABS };
