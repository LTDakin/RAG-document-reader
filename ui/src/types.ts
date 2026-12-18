import type { Intent } from "@blueprintjs/core";

export type DocumentSummary = {
  id: number;
  original_filename: string;
  content_type: string | null;
  size_bytes: number;
  created_at: string;
  text_length: number;
};

export type StatusMessage = {
  text: string;
  intent: Intent;
};
