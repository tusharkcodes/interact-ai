import { useEffect, useState } from "react";
import { CreateAgentForm } from "./CreateAgentForm";
import { list_Knowledge_Bases } from "../../../services/api/agents/agents.js";

/**
 * Agents tab — create and configure agents.
 * Loads existing knowledge bases when this tab opens.
 */
export function Agents({ tools, onCreate }) {
  const [knowledgeBases, setKnowledgeBases] = useState([]);
  const [loadingKnowledgeBases, setLoadingKnowledgeBases] = useState(true);
  const [knowledgeBasesError, setKnowledgeBasesError] = useState("");

  useEffect(() => {
    let cancelled = false;

    async function loadKnowledgeBases() {
      setLoadingKnowledgeBases(true);
      setKnowledgeBasesError("");

      try {
        const response = await list_Knowledge_Bases();
        const items = response.data?.knowledge_bases ?? [];

        if (!cancelled) {
          setKnowledgeBases(
            items.map((kb) => ({
              id: kb.id,
              name: kb.name,
              status: kb.status,
            })),
          );
        }
      } catch (error) {
        if (!cancelled) {
          const detail = error.response?.data?.detail;
          setKnowledgeBasesError(
            typeof detail === "string"
              ? detail
              : error.message || "Failed to load knowledge bases",
          );
          setKnowledgeBases([]);
        }
        console.error(
          "Failed to load knowledge bases:",
          error.response?.data || error.message,
        );
      } finally {
        if (!cancelled) {
          setLoadingKnowledgeBases(false);
        }
      }
    }

    loadKnowledgeBases();

    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <s-stack direction="block" gap="large">
      <s-paragraph>
        Name the agent, choose channel and LLM settings, then attach knowledge
        bases and tools.
      </s-paragraph>

      {knowledgeBasesError ? (
        <s-banner tone="critical">{knowledgeBasesError}</s-banner>
      ) : null}

      {loadingKnowledgeBases ? (
        <s-paragraph color="subdued">Loading knowledge bases…</s-paragraph>
      ) : null}

      <CreateAgentForm
        knowledgeBases={knowledgeBases}
        tools={tools}
        onCreate={onCreate}
      />
    </s-stack>
  );
}
