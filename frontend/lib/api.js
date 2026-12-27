export const API = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

export async function getClients() {
  const res = await fetch(`${API}/clients`);
  if (!res.ok) throw new Error("Could not load clients");
  const data = await res.json();
  return data.clients;
}

export async function uploadDocument(file, clientName, docType) {
  const form = new FormData();
  form.append("file", file);
  form.append("client_name", clientName);
  form.append("doc_type", docType);

  const res = await fetch(`${API}/upload`, { method: "POST", body: form });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Upload failed");
  return data;
}

export async function askQuestion(question, clientName) {
  const res = await fetch(`${API}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, client_name: clientName }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Request failed");
  return data;
}

export async function checkScope(requestText, clientName) {
  const res = await fetch(`${API}/scope-check`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ request_text: requestText, client_name: clientName }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || "Scope check failed");
  return data;
}