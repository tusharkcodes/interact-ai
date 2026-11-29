import { useEffect, useRef, useState } from "react";
import { AgentListItem } from "./AgentListItem";
import { list_Agents } from "../../../services/api/agents/agents.js";

function mapAgentForUi(agent) {
  const knowledgeBases = agent.knowledge_base_name
    ? [agent.knowledge_base_name]
    : [];
  const tools = Array.isArray(agent.tool_ids) ? agent.tool_ids : [];

  return {
    id: agent.id,
    name: agent.name,
    channel: agent.channel,
    status: agent.status,
    isDefault: agent.is_default,
    model: agent.llm_config?.model,
    temperature: agent.llm_config?.temperature,
    systemPrompt: agent.system_prompt,
    knowledgeBaseId: agent.knowledge_base_id,
    knowledgeBases,
    tools,
    raw: agent,
  };
}

/**
 * Vertical list of created agents for the current shop/tenant.
 * Loads from GET /api/agent/list on mount.
 */
export function AgentList({ onLoaded }) {
  const [agents, setAgents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const onLoadedRef = useRef(onLoaded);

  useEffect(() => {
    onLoadedRef.current = onLoaded;
  }, [onLoaded]);

  useEffect(() => {
    let cancelled = false;

    async function loadAgents() {
      setLoading(true);
      setError("");

      try {
        const response = await list_Agents();
        const items = (response.data?.agents ?? []).map(mapAgentForUi);

        if (!cancelled) {
          setAgents(items);
          onLoadedRef.current?.(items);
        }
      } catch (err) {
        if (!cancelled) {
          const detail = err.response?.data?.detail;
          setError(
            typeof detail === "string"
              ? detail
              : err.message || "Failed to load agents",
          );
          setAgents([]);
          onLoadedRef.current?.([]);
        }
        console.error(
          "Failed to load agents:",
          err.response?.data || err.message,
        );
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    loadAgents();

    return () => {
      cancelled = true;
    };
  }, []);

  if (loading) {
    return (
      <s-section heading="Created agents">
        <s-paragraph color="subdued">Loading agents…</s-paragraph>
      </s-section>
    );
  }

  if (error) {
    return (
      <s-section heading="Created agents">
        <s-banner tone="critical">{error}</s-banner>
      </s-section>
    );
  }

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
