import { CreateAgentForm } from "./CreateAgentForm";

/**
 * Agents tab — create and configure agents.
 */
export function Agents({ knowledgeBases, tools, onCreate }) {
  return (
    <s-stack direction="block" gap="large">
      <s-paragraph>
        Name the agent, choose channel and LLM settings, then attach knowledge
        bases and tools.
      </s-paragraph>
      <CreateAgentForm
        knowledgeBases={knowledgeBases}
        tools={tools}
        onCreate={onCreate}
      />
    </s-stack>
  );
}
