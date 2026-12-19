import { FormEvent, useEffect, useRef, useState } from "react";

type Message = {
  text: string;
  sender: "user" | "bot";
};

type ChatProps = {
  title: string;
};

type ShopifyWindow = Window & {
  Shopify?: {
    shop?: string;
  };
};

function getShopDomain() {
  return ((window as ShopifyWindow).Shopify?.shop || "").trim().toLowerCase();
}

function errorText(data: unknown, fallback: string) {
  if (!data || typeof data !== "object") return fallback;
  const detail = (data as { detail?: unknown }).detail;
  if (typeof detail === "string" && detail.trim()) return detail;
  return fallback;
}

export function Chat({ title }: ChatProps) {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([
    { text: "Hi! 👋 How can I help you today?", sender: "bot" },
  ]);
  const messagesRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (open) {
      inputRef.current?.focus();
    }
  }, [open]);

  useEffect(() => {
    const el = messagesRef.current;
    if (el) {
      el.scrollTop = el.scrollHeight;
    }
  }, [messages, sending]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const question = input.trim();
    if (!question || sending) return;

    const shopDomain = getShopDomain();
    setMessages((prev) => [...prev, { text: question, sender: "user" }]);
    setInput("");

    if (!shopDomain) {
      setMessages((prev) => [
        ...prev,
        {
          text: "Could not detect the shop domain for this storefront.",
          sender: "bot",
        },
      ]);
      return;
    }

    setSending(true);
    try {
      const response = await fetch("/apps/interact-ai/chat", {
        method: "POST",
        headers: {
          Accept: "application/json",
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          shop_domain: shopDomain,
          message: question,
          conversation_id: conversationId,
        }),
      });

      const data = await response.json().catch(() => null);
      if (!response.ok) {
        throw new Error(
          errorText(data, `Chat request failed (${response.status}).`),
        );
      }

      const nextConversationId =
        typeof data?.conversation_id === "string"
          ? data.conversation_id
          : conversationId;
      if (nextConversationId) {
        setConversationId(nextConversationId);
      }

      const answer =
        typeof data?.answer === "string" && data.answer.trim()
          ? data.answer.trim()
          : "No reply returned from the assistant.";

      setMessages((prev) => [...prev, { text: answer, sender: "bot" }]);
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Failed to reach the assistant.";
      setMessages((prev) => [...prev, { text: message, sender: "bot" }]);
    } finally {
      setSending(false);
    }
  }

  return (
    <div id="interact-ai-widget">
      <button
        id="interact-ai-toggle"
        type="button"
        aria-label="Open chat"
        hidden={open}
        onClick={() => setOpen(true)}
      >
        Chat with us
      </button>

      <section id="interact-ai-panel" hidden={!open}>
        <header id="interact-ai-header">
          <strong id="interact-ai-title">{title}</strong>
          <button
            id="interact-ai-close"
            type="button"
            aria-label="Close chat"
            onClick={() => setOpen(false)}
          >
            ×
          </button>
        </header>

        <div id="interact-ai-messages" aria-live="polite" ref={messagesRef}>
          {messages.map((message, index) => (
            <div
              key={`${message.sender}-${index}`}
              className={`interact-ai-message ${message.sender}`}
            >
              {message.text}
            </div>
          ))}
          {sending ? (
            <div className="interact-ai-message bot">Thinking…</div>
          ) : null}
        </div>

        <form id="interact-ai-form" onSubmit={handleSubmit}>
          <input
            id="interact-ai-input"
            ref={inputRef}
            type="text"
            placeholder="Ask a question..."
            autoComplete="off"
            required
            value={input}
            disabled={sending}
            onChange={(event) => setInput(event.target.value)}
          />
          <button type="submit" disabled={sending}>
            Send
          </button>
        </form>
      </section>
    </div>
  );
}
