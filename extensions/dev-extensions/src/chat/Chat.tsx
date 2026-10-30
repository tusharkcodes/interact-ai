import { FormEvent, useEffect, useRef, useState } from "react";

type Message = {
  text: string;
  sender: "user" | "bot";
};

type ChatProps = {
  title: string;
};

export function Chat({ title }: ChatProps) {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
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
  }, [messages]);

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const question = input.trim();
    if (!question) return;

    setMessages((prev) => [...prev, { text: question, sender: "user" }]);
    setInput("");

    window.setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        {
          text: "Thanks for your question! Our AI assistant will be connected here soon.",
          sender: "bot",
        },
      ]);
    }, 400);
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
            onChange={(event) => setInput(event.target.value)}
          />
          <button type="submit">Send</button>
        </form>
      </section>
    </div>
  );
}
