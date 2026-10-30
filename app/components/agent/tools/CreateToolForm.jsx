import { useState } from "react";

/**
 * Create a tool the agent can call.
 */
export function CreateToolForm({ onCreate }) {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [type, setType] = useState("search-products");

  function handleSubmit(event) {
    event.preventDefault();
    if (!name.trim()) return;

    onCreate?.({
      id: `tool-${Date.now()}`,
      name: name.trim(),
      description: description.trim(),
      type,
    });

    setName("");
    setDescription("");
    setType("search-products");
  }

  return (
    <s-section heading="Create tool">
      <s-form onSubmit={handleSubmit}>
        <s-stack direction="block" gap="base">
          <s-text-field
            label="Tool name"
            value={name}
            placeholder="e.g. Search products"
            onInput={(event) => setName(event.currentTarget.value)}
          />

          <s-select
            label="Tool type"
            value={type}
            onChange={(event) => setType(event.currentTarget.value)}
          >
            <s-option value="search-products">Search products</s-option>
            <s-option value="check-order">Check order status</s-option>
            <s-option value="create-ticket">Create support ticket</s-option>
            <s-option value="custom">Custom / API</s-option>
          </s-select>

          <s-text-area
            label="Description"
            value={description}
            rows={3}
            placeholder="What this tool does and when the agent should use it"
            onInput={(event) => setDescription(event.currentTarget.value)}
          />

          <s-button type="submit" variant="primary">
            Save tool
          </s-button>
        </s-stack>
      </s-form>
    </s-section>
  );
}
