import api from "../api";

async function upload_Agent_Knowledge_Base(formData) {
  // Let the browser set multipart boundaries; only extend timeout for MiniLM.
  const response = await api.post("/api/documents/upload-data", formData, {
    timeout: 120000,
  });

  return response;
}

export default upload_Agent_Knowledge_Base;
