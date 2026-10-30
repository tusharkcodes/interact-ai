import { useState } from "react";

/**
 * Test an agent with its knowledge base + tools before going live.
 */
export function Playground({ agents = [] }) {
  const [selectedAgentId, setSelectedAgentId] = useState(agents[0]?.id ?? "");
  const [message, setMessage] = useState("");
  const [log, setLog] = useState([]);

  const selectedAgent =
    agents.find((agent) => agent.id === selectedAgentId) ?? null;

  function handleSend(event) {
    event.preventDefault();
    if (!selectedAgent || !message.trim()) return;

    const userText = message.trim();
    const reply = buildDemoReply(selectedAgent, userText);

    setLog((prev) => [
      ...prev,
      { id: `u-${Date.now()}`, role: "user", text: userText },
      { id: `a-${Date.now() + 1}`, role: "agent", text: reply },
    ]);
    setMessage("");
  }

  return (
    <s-stack direction="block" gap="large">
      <s-section heading="Playground">
        <s-paragraph>
          Pick an agent and send a test message to check knowledge base and tool
          behavior (demo replies for now — no live LLM yet).
        </s-paragraph>

        {agents.length === 0 ? (
          <s-banner tone="warning">
            Create an agent first in the Agents tab.
          </s-banner>
        ) : (
          <s-stack direction="block" gap="base">
            <s-select
              label="Agent"
              value={selectedAgentId}
              onChange={(event) =>
                setSelectedAgentId(event.currentTarget.value)
              }
            >
              {agents.map((agent) => (
                <s-option key={agent.id} value={agent.id}>
                  {agent.name}
                </s-option>
              ))}
            </s-select>

            {selectedAgent ? (
              <s-box padding="base" background="subdued" borderRadius="base">
                <s-stack direction="block" gap="small">
                  <s-text>
                    Model: {selectedAgent.model} · Temp:{" "}
                    {selectedAgent.temperature}
                  </s-text>
                  <s-text>
                    Knowledge:{" "}
                    {(selectedAgent.knowledgeBases ?? []).join(", ") || "None"}
                  </s-text>
                  <s-text>
                    Tools: {(selectedAgent.tools ?? []).join(", ") || "None"}
                  </s-text>
                </s-stack>
              </s-box>
            ) : null}

            <s-form onSubmit={handleSend}>
              <s-stack direction="block" gap="base">
                <s-text-area
                  label="Test message"
                  value={message}
                  rows={3}
                  placeholder="Ask something a shopper might ask…"
                  onInput={(event) => setMessage(event.currentTarget.value)}
                />
                <s-button type="submit" variant="primary">
                  Send test
                </s-button>
              </s-stack>
            </s-form>
          </s-stack>
        )}
      </s-section>

      <s-section heading="Conversation">
        {log.length === 0 ? (
          <s-paragraph color="subdued">No test messages yet.</s-paragraph>
        ) : (
          <s-stack direction="block" gap="base">
            {log.map((entry) => (
              <s-box
                key={entry.id}
                padding="base"
                border="base"
                borderRadius="base"
              >
                <s-stack direction="block" gap="small">
                  <s-badge
                    tone={entry.role === "user" ? "info" : "success"}
                  >
                    {entry.role === "user" ? "You" : "Agent"}
                  </s-badge>
                  <s-paragraph>{entry.text}</s-paragraph>
                </s-stack>
              </s-box>
            ))}
          </s-stack>
        )}
      </s-section>
    </s-stack>
  );
}

function buildDemoReply(agent, userText) {
  const kb =
    (agent.knowledgeBases ?? []).join(", ") || "no knowledge base";
  const tools = (agent.tools ?? []).join(", ") || "no tools";

  return (
    `Demo reply from "${agent.name}". ` +
    `You said: "${userText}". ` +
    `Using knowledge base (${kb}) and tools (${tools}). ` +
    `Connect a real LLM later for live answers.`
  );
}
