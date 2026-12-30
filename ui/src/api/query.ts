import type { QueryResponse } from "../types";

const API_URL = "http://localhost:8000";

export async function queryQuestion(
  query: string,
  signal?: AbortSignal,
): Promise<QueryResponse> {
  // FastAPI reads query_text as a plain query param, not a JSON body.
  const params = new URLSearchParams({ query_text: query });
  const res = await fetch(`${API_URL}/query?${params}`, {
    method: "POST",
    signal,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error ?? data.detail ?? "Query failed");
  return data;
}
