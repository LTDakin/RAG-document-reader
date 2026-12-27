import type { DocumentSummary } from "../types";

const API_URL = "http://localhost:8000";

export async function listDocuments(): Promise<DocumentSummary[]> {
  const res = await fetch(`${API_URL}/documents`);
  if (!res.ok) throw new Error("Failed to load documents");
  return (await res.json()).documents;
}

export async function uploadDocument(document: File): Promise<DocumentSummary> {
  // FormData builds a multipart/form-data body. The field name "file" must
  // match FastAPI's `file: UploadFile = File(...)` parameter; FastAPI still
  // calls the multipart field "file" by default.
  const form = new FormData();
  form.append("file", document);
  const res = await fetch(`${API_URL}/documents`, { method: "POST", body: form });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail ?? "Upload failed");
  return data;
}

export async function deleteDocument(id: number): Promise<void> {
  const res = await fetch(`${API_URL}/documents/${id}`, { method: "DELETE" });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail ?? "Delete failed");
  }
}
