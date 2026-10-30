import { useState } from "react";
import { AgentsTabNav } from "./AgentsTabNav";
import { AgentHome } from "./agenthome/AgentHome";
import { KnowledgeBase } from "./knowledgebase/KnowledgeBase";
import { Agents } from "./agents/Agents";
import { Tools } from "./tools/Tools";
import { Playground } from "./playground/Playground";

/**
 * Agents page shell: tabs + shared local state for all agent sections.
 */
export function AgentsWorkspace() {
  const [activeTab, setActiveTab] = useState("overview");
  const [knowledgeBases, setKnowledgeBases] = useState([]);
  const [tools, setTools] = useState([]);
  const [agents, setAgents] = useState([]);
  const [conversationsUsed] = useState(0);
  const [conversationsRemaining] = useState(1000);

  function handleCreateKnowledgeBase(item) {
    setKnowledgeBases((prev) => [item, ...prev]);
  }

  function handleCreateTool(item) {
    setTools((prev) => [item, ...prev]);
  }

  function handleCreateAgent(item) {
    setAgents((prev) => [item, ...prev]);
    setActiveTab("overview");
  }

  return (
    <s-stack direction="block" gap="large">
      <AgentsTabNav activeTab={activeTab} onChange={setActiveTab} />

      {activeTab === "overview" && (
        <AgentHome
          totalAgents={agents.length}
          conversationsUsed={conversationsUsed}
          conversationsRemaining={conversationsRemaining}
          agents={agents}
        />
      )}

      {activeTab === "knowledgebase" && (
        <KnowledgeBase
          items={knowledgeBases}
          onCreate={handleCreateKnowledgeBase}
        />
      )}

      {activeTab === "agents" && (
        <Agents
          knowledgeBases={knowledgeBases}
          tools={tools}
          onCreate={handleCreateAgent}
        />
      )}

      {activeTab === "tools" && (
        <Tools tools={tools} onCreate={handleCreateTool} />
      )}

      {activeTab === "playground" && <Playground agents={agents} />}
    </s-stack>
  );
}
