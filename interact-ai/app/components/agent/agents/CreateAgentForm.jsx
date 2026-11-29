import { useState } from "react";
import { create_Agent } from "../../../services/api/agents/agents.js";

const DEFAULT_FORM = {
  name: "",
  channel: "store-widget",
  modelMode: "default",
  customModel: "",
  apiKey: "",
  temperature: "0.3",
  systemPrompt:
    "You are a helpful shopping assistant. Answer using the store knowledge base.",
  welcomeMessage: "",
  knowledgeBaseId: "",
  toolIds: [],
  status: "draft",
  isDefault: false,
};

/**
 * Form to create an agent.
 * Sends nested llm_config: model "default" or a custom model name.
 */
export function CreateAgentForm({
  knowledgeBases = [],
  tools = [],
  onCreate,
}) {
  const [form, setForm] = useState(DEFAULT_FORM);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  function updateField(field, value) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  function toggleToolId(id) {
    setForm((prev) => {
      const next = prev.toolIds.includes(id)
        ? prev.toolIds.filter((item) => item !== id)
        : [...prev.toolIds, id];
      return { ...prev, toolIds: next };
    });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    if (!form.name.trim() || submitting) return;

    if (form.modelMode === "custom" && !form.customModel.trim()) {
      setError("Enter a custom model name, or choose Default.");
      return;
    }

    setSubmitting(true);
    setError("");

    const selectedKnowledgeBase = knowledgeBases.find(
      (kb) => kb.id === form.knowledgeBaseId,
    );
    const selectedTools = tools.filter((tool) =>
      form.toolIds.includes(tool.id),
    );

    const llmConfig =
      form.modelMode === "default"
        ? {
            model: "default",
            temperature: Number(form.temperature),
          }
        : {
            model: form.customModel.trim(),
            temperature: Number(form.temperature),
            ...(form.apiKey.trim()
              ? { api_key: form.apiKey.trim() }
              : {}),
          };

    // Matches CreateAgentRequest in agent_route.py
    const payload = {
      name: form.name.trim(),
      channel: form.channel,
      llm_config: llmConfig,
      system_prompt: form.systemPrompt.trim() || null,
      welcome_message: form.welcomeMessage.trim() || null,
      knowledge_base_id: form.knowledgeBaseId || null,
      tool_ids: form.toolIds,
      status: form.status,
      is_default: form.isDefault,
    };

    try {
      const response = await create_Agent(payload);
      const agent = response.data?.agent;

      onCreate?.({
        id: agent?.id ?? `agent-${Date.now()}`,
        name: agent?.name ?? payload.name,
        channel: agent?.channel ?? payload.channel,
        model: agent?.llm_config?.model ?? llmConfig.model,
        temperature: String(
          agent?.llm_config?.temperature ?? llmConfig.temperature,
        ),
        systemPrompt: agent?.system_prompt ?? payload.system_prompt,
        welcomeMessage: agent?.welcome_message ?? payload.welcome_message,
        knowledgeBases: selectedKnowledgeBase
          ? [selectedKnowledgeBase.name]
          : [],
        tools: selectedTools.map((tool) => tool.name),
        knowledgeBaseId: agent?.knowledge_base_id ?? payload.knowledge_base_id,
        toolIds: agent?.tool_config?.tools ?? payload.tool_ids,
        status: agent?.status ?? payload.status,
        isDefault: agent?.is_default ?? payload.is_default,
        raw: agent ?? null,
      });

      setForm(DEFAULT_FORM);
    } catch (err) {
      const detail = err.response?.data?.detail;
      const message =
        typeof detail === "string"
          ? detail
          : detail?.message || err.message || "Failed to create agent";
      setError(message);
      console.error("Create agent failed:", err.response?.data || err.message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <s-section heading="Create agent">
      <s-form onSubmit={handleSubmit}>
        <s-stack direction="block" gap="base">
          {error ? <s-banner tone="critical">{error}</s-banner> : null}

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
            value={form.modelMode}
            onChange={(event) =>
              updateField("modelMode", event.currentTarget.value)
            }
          >
            <s-option value="default">Default (platform credentials)</s-option>
            <s-option value="custom">Custom model</s-option>
          </s-select>

          {form.modelMode === "custom" ? (
            <s-stack direction="block" gap="base">
              <s-text-field
                label="Custom model name"
                value={form.customModel}
                placeholder="e.g. Qwen/Qwen3.6-27B or gpt-4o-mini"
                onInput={(event) =>
                  updateField("customModel", event.currentTarget.value)
                }
              />
              <s-text-field
                label="API key (optional)"
                value={form.apiKey}
                placeholder="Provider API key for this custom model"
                onInput={(event) =>
                  updateField("apiKey", event.currentTarget.value)
                }
              />
            </s-stack>
          ) : (
            <s-paragraph color="subdued">
              Uses the default LLM credentials stored for subject{" "}
              <s-text type="strong">llm</s-text>.
            </s-paragraph>
          )}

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

          <s-text-field
            label="Welcome message"
            value={form.welcomeMessage}
            placeholder="Optional greeting shown to shoppers"
            onInput={(event) =>
              updateField("welcomeMessage", event.currentTarget.value)
            }
          />

          <s-select
            label="Knowledge base"
            value={form.knowledgeBaseId}
            onChange={(event) =>
              updateField("knowledgeBaseId", event.currentTarget.value)
            }
          >
            <s-option value="">None</s-option>
            {knowledgeBases.map((kb) => (
              <s-option key={kb.id} value={kb.id}>
                {kb.name}
              </s-option>
            ))}
          </s-select>

          {knowledgeBases.length === 0 ? (
            <s-paragraph color="subdued">
              No knowledge bases yet. Create one in the Knowledge Base tab.
            </s-paragraph>
          ) : null}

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
                  onChange={() => toggleToolId(tool.id)}
                />
              ))
            )}
          </s-stack>

          <s-select
            label="Status"
            value={form.status}
            onChange={(event) =>
              updateField("status", event.currentTarget.value)
            }
          >
            <s-option value="draft">Draft</s-option>
            <s-option value="active">Active</s-option>
            <s-option value="inactive">Inactive</s-option>
          </s-select>

          <s-checkbox
            label="Set as default agent for this store"
            checked={form.isDefault}
            onChange={() => updateField("isDefault", !form.isDefault)}
          />

          <s-button
            type="submit"
            variant="primary"
            onClick={handleSubmit}
            {...(submitting ? { loading: true } : {})}
          >
            {submitting ? "Creating…" : "Create agent"}
          </s-button>
        </s-stack>
      </s-form>
    </s-section>
  );
}
