
import { useState } from "react";
import { boundary } from "@shopify/shopify-app-react-router/server";
import { authenticate } from "../shopify.server";

export const loader = async ({ request }) => {
  await authenticate.admin(request);
  return null;
};

export default function Index() {
  const [activeTab, setActiveTab] = useState("Overview");
  const [agentName, setAgentName] = useState("Interact AI Assistant");
  const [instructions, setInstructions] = useState(
    "You are a helpful shopping assistant. Answer using the store's product information."
  );
  const [model, setModel] = useState("gpt-4o-mini");
  const [temperature, setTemperature] = useState("0.3");
  const [welcomeMessage, setWelcomeMessage] = useState(
    "Hi! How can I help you today?"
  );
  const [accentColor, setAccentColor] = useState("#17324d");
  const [position, setPosition] = useState("Bottom right");
  const [enabled, setEnabled] = useState(true);

  const tabs = [
    "Overview",
    "AI Agent",
    "Knowledge Base",
    "Chat Widget",
    "Conversations",
    "Settings",
  ];

  return (
    <s-page heading="Interact AI">
      <s-section>
        <s-stack direction="inline" gap="small">
          {tabs.map((tab) => (
            <s-button
              key={tab}
              variant={activeTab === tab ? "primary" : "tertiary"}
              onClick={() => setActiveTab(tab)}
            >
              {tab}
            </s-button>
          ))}
        </s-stack>
      </s-section>

      {activeTab === "Overview" && (
        <>
          <s-section heading="Welcome to Interact AI">
            <s-paragraph>
              Manage your AI shopping assistant, knowledge sources, and
              storefront chat experience from one place.
            </s-paragraph>
            <s-stack direction="inline" gap="base">
              <s-badge color={enabled ? "success" : "critical"}>
                {enabled ? "Widget enabled in settings" : "Widget disabled in settings"}
              </s-badge>
              <s-badge color="info">Development</s-badge>
            </s-stack>
          </s-section>

          <s-grid gridTemplateColumns="repeat(2, minmax(0, 1fr))" gap="base">
            <s-grid-item>
              <s-section heading="AI Agent">
                <s-paragraph>{agentName}</s-paragraph>
                <s-button onClick={() => setActiveTab("AI Agent")}>
                  Configure agent
                </s-button>
              </s-section>
            </s-grid-item>
            <s-grid-item>
              <s-section heading="Chat Widget">
                <s-paragraph>
                  Customize the storefront chat appearance and welcome message.
                </s-paragraph>
                <s-button onClick={() => setActiveTab("Chat Widget")}>
                  Customize widget
                </s-button>
              </s-section>
            </s-grid-item>
            <s-grid-item>
              <s-section heading="Knowledge Base">
                <s-paragraph>
                  Prepare product information, FAQs, and store policies for RAG.
                </s-paragraph>
                <s-button onClick={() => setActiveTab("Knowledge Base")}>
                  Manage knowledge
                </s-button>
              </s-section>
            </s-grid-item>
            <s-grid-item>
              <s-section heading="Conversations">
                <s-paragraph>
                  Customer conversation history will appear here once connected.
                </s-paragraph>
                <s-button onClick={() => setActiveTab("Conversations")}>
                  View conversations
                </s-button>
              </s-section>
            </s-grid-item>
          </s-grid>
        </>
      )}

      {activeTab === "AI Agent" && (
        <s-section heading="AI Agent Configuration">
          <s-paragraph>
            Configure the behavior you want your shopping assistant to use.
          </s-paragraph>

          <s-form>
            <s-stack direction="block" gap="base">
              <s-text-field
                label="Agent name"
                value={agentName}
                onInput={(event) => setAgentName(event.currentTarget.value)}
              />

              <s-select
                label="Model"
                value={model}
                onChange={(event) => setModel(event.currentTarget.value)}
              >
                <s-option value="gpt-4o-mini">GPT-4o mini</s-option>
                <s-option value="gpt-4o">GPT-4o</s-option>
                <s-option value="claude">Claude (backend integration required)</s-option>
                <s-option value="ollama">Local Ollama (backend integration required)</s-option>
              </s-select>

              <s-select
                label="Temperature"
                value={temperature}
                onChange={(event) => setTemperature(event.currentTarget.value)}
              >
                <s-option value="0">0 — More predictable</s-option>
                <s-option value="0.3">0.3 — Balanced</s-option>
                <s-option value="0.7">0.7 — More creative</s-option>
                <s-option value="1">1 — Highly creative</s-option>
              </s-select>

              <s-text-area
                label="System instructions"
                value={instructions}
                onInput={(event) => setInstructions(event.currentTarget.value)}
                rows={6}
              />

              <s-paragraph>
                Current selection: {model}, temperature {temperature}.
              </s-paragraph>
              <s-button
                variant="primary"
                onClick={() =>
                  shopifyToast(
                    "These settings are temporary and are not saved yet."
                  )
                }
              >
                Save configuration
              </s-button>
            </s-stack>
          </s-form>
        </s-section>
      )}

      {activeTab === "Knowledge Base" && (
        <s-section heading="Knowledge Base">
          <s-paragraph>
            Next, we'll connect Shopify products, FAQs, policy documents, and
            your vector database so the agent can retrieve relevant information.
          </s-paragraph>
          <s-banner>
            Knowledge ingestion and RAG retrieval have not been connected yet.
          </s-banner>
        </s-section>
      )}

      {activeTab === "Chat Widget" && (
        <s-section heading="Chat Widget Customization">
          <s-stack direction="block" gap="base">
            <s-checkbox
              label="Enable chat widget"
              checked={enabled}
              onChange={(event) => setEnabled(event.currentTarget.checked)}
            />

            <s-text-field
              label="Welcome message"
              value={welcomeMessage}
              onInput={(event) => setWelcomeMessage(event.currentTarget.value)}
            />

            <s-text-field
              label="Accent color (hex)"
              value={accentColor}
              onInput={(event) => setAccentColor(event.currentTarget.value)}
            />

            <s-select
              label="Widget position"
              value={position}
              onChange={(event) => setPosition(event.currentTarget.value)}
            >
              <s-option value="Bottom right">Bottom right</s-option>
              <s-option value="Bottom left">Bottom left</s-option>
            </s-select>

            <s-box
              padding="base"
              borderWidth="base"
              borderRadius="base"
            >
              <s-heading>Preview settings</s-heading>
              <s-paragraph>{welcomeMessage}</s-paragraph>
              <s-paragraph>
                Position: {position} · Accent: {accentColor}
              </s-paragraph>
            </s-box>

            <s-button
              variant="primary"
              onClick={() =>
                shopifyToast(
                  "Widget settings are temporary and are not saved yet."
                )
              }
            >
              Save widget settings
            </s-button>
          </s-stack>
        </s-section>
      )}

      {activeTab === "Conversations" && (
        <s-section heading="Conversations">
          <s-paragraph>
            No conversation records are connected yet. We'll add conversation
            storage and history after connecting the chat API.
          </s-paragraph>
        </s-section>
      )}

      {activeTab === "Settings" && (
        <s-section heading="Settings">
          <s-paragraph>
            Store-specific settings, backend connection status, and subscription
            settings will be managed here.
          </s-paragraph>
        </s-section>
      )}
    </s-page>
  );
}

function shopifyToast(message) {
  if (typeof window !== "undefined" && window.shopify?.toast) {
    window.shopify.toast.show(message);
  } else {
    console.info(message);
  }
}

export const headers = (headersArgs) => boundary.headers(headersArgs);
