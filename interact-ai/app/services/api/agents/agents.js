import api from "../api";

async function upload_Agent_Knowledge_Base(formData) {
  // Let the browser set multipart boundaries; only extend timeout for MiniLM.
  const response = await api.post("/api/documents/upload-data", formData, {
    timeout: 120000,
  });

  return response;
}

/**
 * Create a store agent. Session token is attached by the shared axios interceptor.
 * Payload matches CreateAgentRequest on POST /api/agent/create.
 */
export async function create_Agent(payload) {
  const response = await api.post("/api/agent/create", payload, {
    headers: {
      "Content-Type": "application/json",
    },
  });

  return response;
}

/**
 * Fetch active knowledge bases for the shop (used by agent create select).
 */
export async function list_Knowledge_Bases() {
  const response = await api.get("/api/documents/knowledge-bases");
  return response;
}

/**
 * Fetch agents for the authenticated shop/tenant.
 */
export async function list_Agents() {
  const response = await api.get("/api/agent/list");
  return response;
}


export async function get_Agent_By_Id(agentId) {
  return await api.get(`/api/agent/${agentId}`);
}


export async function update_Agent(id, payload) {
  return await api.put(`/api/agent/${id}`, payload);
}

/**
 * Chat with a store agent (Playground) via POST /api/chat/completion.
 */
export async function chat_Agent({ agentId, message, conversationId = null }) {
  const response = await api.post(
    "/api/chat/completion",
    {
      agent_id: agentId,
      message,
      conversation_id: conversationId,
    },
    {
      headers: {
        "Content-Type": "application/json",
      },
      timeout: 120000,
    },
  );
  return response;
}

export default upload_Agent_Knowledge_Base;
