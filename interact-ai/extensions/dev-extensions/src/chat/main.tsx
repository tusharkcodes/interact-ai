import { createRoot } from "react-dom/client";
import { Chat } from "./Chat";

const ROOT_ID = "interact-ai-chat-root";

function mount() {
  const root = document.getElementById(ROOT_ID);
  if (!root) return;

  const title = root.dataset.chatTitle || "Chat with us";
  createRoot(root).render(<Chat title={title} />);
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", mount);
} else {
  mount();
}
