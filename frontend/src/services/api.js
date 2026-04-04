const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:4000";

async function parseJson(response) {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data?.message || "Request failed");
  }
  return data;
}

export async function getServerHealth() {
  const response = await fetch(`${API_BASE_URL}/serverhealth`);
  return parseJson(response);
}

export async function runAssessment(payload) {
  const response = await fetch(`${API_BASE_URL}/api/assessment`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return parseJson(response);
}
