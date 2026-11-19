import { useState } from "react";
import upload_Agent_Knowledge_Base from "../../../services/api/agents/agents.js";

export function KnowledgeBaseForm({ onCreate }) {
  const [name, setName] = useState("");
  const [section, setSection] = useState("");
  const [fileName, setFileName] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);

  async function handleSubmit(event) {
    event.preventDefault();

    if (!name.trim()) {
      console.error("Knowledge base name is required");
      return;
    }

    if (!selectedFile) {
      console.error("Please select a file");
      return;
    }

    const formData = new FormData();

    formData.append("name", name.trim());
    formData.append("section", section.trim() || "General");
    formData.append("file", selectedFile);

    try {
      const response = await upload_Agent_Knowledge_Base(formData);
      const payload = response.data;

      onCreate?.({
        id: payload?.knowledge_base?.id ?? `kb-${Date.now()}`,
        name: payload?.knowledge_base?.name ?? name.trim(),
        section: section.trim() || "General",
        fileName: selectedFile.name,
        document: payload?.document ?? null,
      });

      setName("");
      setSection("");
      setSelectedFile(null);
      setFileName("");
    } catch (error) {
      console.error(
        "Upload failed:",
        error.response?.data || error.message
      );
    }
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
            accept=".pdf,.txt,.docx"
            onChange={(event) => {
              const files = event.currentTarget?.files;
              const first = files?.[0];

              setSelectedFile(first ?? null);
              setFileName(first?.name ?? "");
            }}
          />

          {fileName ? (
            <s-paragraph>Selected: {fileName}</s-paragraph>
          ) : null}

          <s-button type="submit" variant="primary" onClick={handleSubmit}>
            Save knowledge base
          </s-button>
        </s-stack>
      </s-form>
    </s-section>
  );
}