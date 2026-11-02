import api from "../api";

async function upload_Agent_Knowledge_Base(formData) {
    try {
        const response = await api.post(
          "/api/documents/upload-data",
          formData
        );
    
        console.log("Backend response:", response);
      } catch (error) {
        console.error(
          "Upload failed:",
          error.response?.data || error.message
        );
      }
}
export default upload_Agent_Knowledge_Base;