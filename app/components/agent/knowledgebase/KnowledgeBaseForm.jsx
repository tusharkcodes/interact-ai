import { useState } from "react";

/**
 * Create a knowledge base: name + file upload + optional section label.
 */
export function KnowledgeBaseForm({ onCreate }) {
  const [name, setName] = useState("");
  const [section, setSection] = useState("");
  const [fileName, setFileName] = useState("");

  function handleSubmit(event) {
    event.preventDefault();
    if (!name.trim()) return;

    onCreate?.({
      id: `kb-${Date.now()}`,
      name: name.trim(),
      section: section.trim() || "General",
      fileName: fileName || "No file selected",
    });

    setName("");
    setSection("");
    setFileName("");
  }

  return (
    <s-section heading="Create knowledge base">
      <s-form onSubmit={handleSubmit}>
        <s-stack direction="block" gap="base">
          <s-text-field
            label="Knowledge base name"
            value={name}
            placeholder="e.g. Product FAQs"
            onInput={(event) => setName(event.currentTarget.value)}
          />

          <s-text-field
            label="Section"
            value={section}
            placeholder="e.g. Shipping, Returns, Products"
            onInput={(event) => setSection(event.currentTarget.value)}
          />

          <s-drop-zone
            label="Upload file"
            accept=".pdf,.txt,.md,.csv,.docx"
            onChange={(event) => {
              const files = event.currentTarget?.files;
              const first = files?.[0];
              setFileName(first?.name ?? "");
            }}
          />

          {fileName ? (
            <s-paragraph>Selected: {fileName}</s-paragraph>
          ) : null}

          <s-button type="submit" variant="primary">
            Save knowledge base
          </s-button>
        </s-stack>
      </s-form>
    </s-section>
  );
}
