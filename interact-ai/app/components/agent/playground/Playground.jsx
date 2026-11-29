import { useEffect, useRef, useState } from "react";
import { chat_Agent } from "../../../services/api/agents/agents.js";
import styles from "./playground.module.css";

/**
 * Test an agent with its saved Groq LLM config.
 * Conversation is scrollable; user bubbles sit on the right, agent on the left.
 */
export function Playground({ agents = [] }) {
  const [selectedAgentId, setSelectedAgentId] = useState(agents[0]?.id ?? "");
  const [message, setMessage] = useState("");
  const [log, setLog] = useState([]);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [conversationId, setConversationId] = useState(null);
  const threadRef = useRef(null);

  const selectedAgent =
    agents.find((agent) => agent.id === selectedAgentId) ?? null;

  useEffect(() => {
    if (!selectedAgentId && agents[0]?.id) {
      setSelectedAgentId(agents[0].id);
    }
  }, [agents, selectedAgentId]);

  useEffect(() => {
    const el = threadRef.current;
    if (el) {
      el.scrollTop = el.scrollHeight;
    }
  }, [log, sending]);

  function handleAgentChange(event) {
    setSelectedAgentId(event.currentTarget.value);
    setLog([]);
    setError("");
    setConversationId(null);
  }

  async function handleSend(event) {
    event.preventDefault();
    if (!selectedAgent || !message.trim() || sending) return;

    const userText = message.trim();
    setSending(true);
    setError("");
    setMessage("");

    setLog((prev) => [
      ...prev,
      { id: `u-${Date.now()}`, role: "user", text: userText },
    ]);

    try {
      const response = await chat_Agent({
        agentId: selectedAgent.id,
        message: userText,
        conversationId,
      });
      const nextConversationId =
        response.data?.conversation_id || conversationId;
      if (nextConversationId) {
        setConversationId(nextConversationId);
      }

      const reply =
        response.data?.answer?.trim() ||
        response.data?.reply?.trim() ||
        "No reply returned from the model.";

      setLog((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "agent",
          text: reply,
        },
      ]);
    } catch (err) {
      const detail = err.response?.data?.detail;
      const status = err.response?.status;
      const detailText =
        typeof detail === "string"
          ? detail
          : Array.isArray(detail)
            ? detail.map((item) => item?.msg || JSON.stringify(item)).join("; ")
            : detail?.message || err.message || "Failed to chat with agent";
      const messageText = status
        ? `[${status}] ${detailText}`
        : detailText;
      setError(messageText);
      setLog((prev) => [
        ...prev,
        {
          id: `e-${Date.now()}`,
          role: "agent",
          text: `Error: ${messageText}`,
          isError: true,
        },
      ]);
      console.error("Agent chat failed:", err.response?.data || err.message);
    } finally {
      setSending(false);
    }
  }

  const modelLabel =
    selectedAgent?.model ||
    selectedAgent?.raw?.llm_config?.model ||
    "—";
  const temperatureLabel =
    selectedAgent?.temperature ??
    selectedAgent?.raw?.llm_config?.temperature ??
    "—";
  const providerLabel =
    selectedAgent?.provider ||
    selectedAgent?.raw?.llm_config?.provider ||
    "groq";

  return (
    <s-stack direction="block" gap="large">
      <s-section heading="Playground">
        <s-paragraph>
          Choose the agent from playground play with us!
        </s-paragraph>

        {error ? <s-banner tone="critical">{error}</s-banner> : null}

        {agents.length === 0 ? (
          <s-banner tone="warning">
            Create an agent first in the Agents tab.
          </s-banner>
        ) : (
          <div className={styles.shell}>
            <s-select
              label="Agent"
              value={selectedAgentId}
              onChange={handleAgentChange}
            >
              {agents.map((agent) => (
                <s-option key={agent.id} value={agent.id}>
                  {agent.name}
                </s-option>
              ))}
            </s-select>

            {selectedAgent ? (
              <div className={styles.meta}>
                <span>
                  Provider: {providerLabel} · Model: {modelLabel} · Temp:{" "}
                  {temperatureLabel}
                </span>
                <span>
                  Knowledge:{" "}
                  {(selectedAgent.knowledgeBases ?? []).join(", ") || "None"}
                </span>
                <span>
                  Tools: {(selectedAgent.tools ?? []).join(", ") || "None"}
                </span>
              </div>
            ) : null}

            <div className={styles.chatCard}>
              <div ref={threadRef} className={styles.thread}>
                {log.length === 0 && !sending ? (
                  <p className={styles.empty}>
                    Ask something a shopper might ask…
                  </p>
                ) : (
                  log.map((entry) => (
                    <div
                      key={entry.id}
                      className={`${styles.row} ${
                        entry.role === "user"
                          ? styles.rowUser
                          : styles.rowAgent
                      }`}
                    >
                      <div
                        className={`${styles.bubble} ${
                          entry.role === "user"
                            ? styles.bubbleUser
                            : styles.bubbleAgent
                        } ${entry.isError ? styles.bubbleError : ""}`}
                      >
                        {entry.text}
                      </div>
                    </div>
                  ))
                )}
                {sending ? (
                  <div className={`${styles.row} ${styles.rowAgent}`}>
                    <div className={`${styles.bubble} ${styles.bubbleAgent}`}>
                      Thinking…
                    </div>
                  </div>
                ) : null}
              </div>

              <form className={styles.composer} onSubmit={handleSend}>
                <input
                  className={styles.input}
                  type="text"
                  value={message}
                  placeholder="Ask something ………"
                  disabled={sending}
                  onChange={(event) => setMessage(event.currentTarget.value)}
                  aria-label="Ask something"
                />
                <s-button
                  className={styles.playButton}
                  type="submit"
                  variant="primary"
                  {...(sending || !message.trim() ? { disabled: true } : {})}
                  {...(sending ? { loading: true } : {})}
                >
                  Play
                </s-button>
              </form>
            </div>
          </div>
        )}
      </s-section>
    </s-stack>
  );
}
