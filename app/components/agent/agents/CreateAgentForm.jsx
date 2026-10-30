import { useState } from "react";

const DEFAULT_FORM = {
  name: "",
  channel: "store-widget",
  model: "gpt-4o-mini",
  temperature: "0.3",
  systemPrompt:
    "You are a helpful shopping assistant. Answer using the store knowledge base.",
  knowledgeBaseIds: [],
  toolIds: [],
};

/**
 * Form to create an agent (name, channel, LLM, temperature, prompt, KB, tools).
 */
export function CreateAgentForm({
  knowledgeBases = [],
  tools = [],
  onCreate,
}) {
  const [form, setForm] = useState(DEFAULT_FORM);

  function updateField(field, value) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  function toggleId(field, id) {
    setForm((prev) => {
      const list = prev[field];
      const next = list.includes(id)
        ? list.filter((item) => item !== id)
        : [...list, id];
      return { ...prev, [field]: next };
    });
  }

  function handleSubmit(event) {
    event.preventDefault();
    if (!form.name.trim()) return;

    const selectedKnowledgeBases = knowledgeBases
      .filter((kb) => form.knowledgeBaseIds.includes(kb.id))
      .map((kb) => kb.name);

    const selectedTools = tools
      .filter((tool) => form.toolIds.includes(tool.id))
      .map((tool) => tool.name);

    onCreate?.({
      id: `agent-${Date.now()}`,
      name: form.name.trim(),
      channel: form.channel,
      model: form.model,
      temperature: form.temperature,
      systemPrompt: form.systemPrompt,
      knowledgeBases: selectedKnowledgeBases,
      tools: selectedTools,
      knowledgeBaseIds: form.knowledgeBaseIds,
      toolIds: form.toolIds,
    });

    setForm(DEFAULT_FORM);
  }

  return (
    <s-section heading="Create agent">
      <s-form onSubmit={handleSubmit}>
        <s-stack direction="block" gap="base">
          <s-text-field
            label="Agent name"
            value={form.name}
            placeholder="e.g. Store Chat Assistant"
            onInput={(event) => updateField("name", event.currentTarget.value)}
          />

          <s-select
            label="Channel"
            value={form.channel}
            onChange={(event) =>
              updateField("channel", event.currentTarget.value)
            }
          >
            <s-option value="store-widget">Store widget (chat)</s-option>
            <s-option value="voice-widget">Store widget (voice)</s-option>
            <s-option value="both">Chat + Voice</s-option>
          </s-select>

          <s-select
            label="LLM"
            value={form.model}
            onChange={(event) => updateField("model", event.currentTarget.value)}
          >
            <s-option value="gpt-4o-mini">GPT-4o mini</s-option>
            <s-option value="gpt-4o">GPT-4o</s-option>
            <s-option value="claude">Claude</s-option>
            <s-option value="ollama">Local Ollama</s-option>
          </s-select>

          <s-select
            label="Temperature"
            value={form.temperature}
            onChange={(event) =>
              updateField("temperature", event.currentTarget.value)
            }
          >
            <s-option value="0">0 — More predictable</s-option>
            <s-option value="0.3">0.3 — Balanced</s-option>
            <s-option value="0.7">0.7 — More creative</s-option>
            <s-option value="1">1 — Highly creative</s-option>
          </s-select>

          <s-text-area
            label="System prompt"
            value={form.systemPrompt}
            rows={5}
            onInput={(event) =>
              updateField("systemPrompt", event.currentTarget.value)
            }
          />

          <s-stack direction="block" gap="small">
            <s-text>Attach knowledge bases</s-text>
            {knowledgeBases.length === 0 ? (
              <s-paragraph color="subdued">
                No knowledge bases yet. Create one in the Knowledge Base tab.
              </s-paragraph>
            ) : (
              knowledgeBases.map((kb) => (
                <s-checkbox
                  key={kb.id}
                  label={kb.name}
                  checked={form.knowledgeBaseIds.includes(kb.id)}
                  onChange={() => toggleId("knowledgeBaseIds", kb.id)}
                />
              ))
            )}
          </s-stack>

          <s-stack direction="block" gap="small">
            <s-text>Attach tools</s-text>
            {tools.length === 0 ? (
              <s-paragraph color="subdued">
                No tools yet. Create one in the Tools tab.
              </s-paragraph>
            ) : (
              tools.map((tool) => (
                <s-checkbox
                  key={tool.id}
                  label={tool.name}
                  checked={form.toolIds.includes(tool.id)}
                  onChange={() => toggleId("toolIds", tool.id)}
                />
              ))
            )}
          </s-stack>

          <s-button type="submit" variant="primary">
            Create agent
          </s-button>
        </s-stack>
      </s-form>
    </s-section>
  );
}
