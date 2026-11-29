import { createRoot } from "react-dom/client";
import { Voice } from "./Voice";
const ROOT_ID = "interact-ai-voice-root";

function mount() {
  const root = document.getElementById(ROOT_ID);
  if (!root) return;

  const title = root.dataset.voiceTitle || "Talk with us";
  createRoot(root).render(<Voice title={title} />);
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", mount);
} else {
  mount();
}
