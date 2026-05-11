import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
});

function apiError(error) {
  return error?.response?.data?.detail || error?.message || "Request failed";
}

export async function uploadFiles(jdText, resumes, linkedinProfiles = []) {
  const formData = new FormData();
  formData.append("jd_text", jdText);
  formData.append("linkedin_profiles", JSON.stringify(linkedinProfiles));
  Array.from(resumes).forEach((resume) => formData.append("resumes", resume));
  try {
    const { data } = await api.post("/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return data;
  } catch (error) {
    throw new Error(apiError(error));
  }
}

export async function analyzeBatch(batchId) {
  try {
    const { data } = await api.post("/analyze", { batch_id: batchId });
    return data;
  } catch (error) {
    throw new Error(apiError(error));
  }
}

export async function getCandidates() {
  const { data } = await api.get("/candidates");
  return data;
}

export async function getAiStatus() {
  const { data } = await api.get("/ai-status");
  return data;
}

export async function getCandidate(id) {
  const { data } = await api.get(`/candidate/${id}`);
  return data;
}

export async function overrideScore(candidateId, newScore, reason) {
  const { data } = await api.post("/override-score", {
    candidate_id: Number(candidateId),
    new_score: Number(newScore),
    reason,
  });
  return data;
}

export async function flagCandidate(candidateId, reason) {
  const { data } = await api.post("/flag-candidate", {
    candidate_id: Number(candidateId),
    reason,
  });
  return data;
}

export async function setCandidateDecision(candidateId, decision, reason = "") {
  const { data } = await api.post("/candidate-decision", {
    candidate_id: Number(candidateId),
    decision,
    reason,
  });
  return data;
}

export const pdfReportUrl = (id) => `${api.defaults.baseURL}/report/pdf/${id}`;
export const jsonReportUrl = (id) => `${api.defaults.baseURL}/report/json/${id}`;
export const shortlistPdfUrl = () => `${api.defaults.baseURL}/report/shortlist/pdf`;
export const shortlistJsonUrl = () => `${api.defaults.baseURL}/report/shortlist/json`;
export const shortlistHtmlUrl = () => `${api.defaults.baseURL}/report/shortlist/html`;
