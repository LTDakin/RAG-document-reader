import type { Intent } from "@blueprintjs/core";

export type DocumentSummary = {
  id: number;
  original_name: string;
  content_type: string | null;
  size_bytes: number;
  created_at: string;
  text_length: number;
};

export type StatusMessage = {
  text: string;
  intent: Intent;
};

export type QueryMatch = {
  chunk_id: number;
  document_id: number;
  document_name: string;
  char_offset: number;
  text: string;
  score: number;
};

export type QueryResponse = {
  query: string;
  matches: QueryMatch[];
};
