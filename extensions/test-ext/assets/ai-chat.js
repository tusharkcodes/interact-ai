
document.addEventListener("DOMContentLoaded", () => {
    const widget = document.getElementById("interact-ai-widget");
    if (!widget) return;
  
    const toggle = document.getElementById("interact-ai-toggle");
    const panel = document.getElementById("interact-ai-panel");
    const close = document.getElementById("interact-ai-close");
    const form = document.getElementById("interact-ai-form");
    const input = document.getElementById("interact-ai-input");
    const messages = document.getElementById("interact-ai-messages");
  
    toggle.addEventListener("click", () => {
      panel.hidden = false;
      toggle.hidden = true;
      input.focus();
    });
  
    close.addEventListener("click", () => {
      panel.hidden = true;
      toggle.hidden = false;
    });
  
    form.addEventListener("submit", (event) => {
      event.preventDefault();
  
      const question = input.value.trim();
      if (!question) return;
  
      addMessage(question, "user");
      input.value = "";
  
      window.setTimeout(() => {
        addMessage(
          "Thanks for your question! Our AI assistant will be connected here soon.",
          "bot"
        );
      }, 400);
    });
  
    function addMessage(text, sender) {
      const message = document.createElement("div");
      message.className = `interact-ai-message ${sender}`;
      message.textContent = text;
      messages.appendChild(message);
      messages.scrollTop = messages.scrollHeight;
    }
  });
  