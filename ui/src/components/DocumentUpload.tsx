import { useState } from "react";
import { Button, Callout, Card, FileInput, H3, Intent } from "@blueprintjs/core";
import type { StatusMessage } from "../types";

type DocumentUploadProps = {
  isUploading: boolean;
  message: StatusMessage | null;
  onUpload: (document: File) => void;
};

export function DocumentUpload({ isUploading, message, onUpload }: DocumentUploadProps) {
  const [selectedDocument, setSelectedDocument] = useState<File | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  function handleDrop(event: React.DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setIsDragging(false);
    const document = event.dataTransfer.files[0];
    if (document) setSelectedDocument(document);
  }

  return (
    <Card style={{ marginBottom: 24 }}>
      <H3 style={{ marginTop: 0 }}>Upload</H3>
      <div
        onDragOver={(event) => {
          event.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        style={{
          border: `1px dashed ${
            isDragging ? "var(--bp-intent-primary-rest)" : "var(--bp-surface-border-color-strong)"
          }`,
          borderRadius: "var(--bp-surface-border-radius)",
          padding: 24,
          marginBottom: 16,
          background: isDragging ? "var(--bp-surface-layer-color-primary)" : "transparent",
        }}
      >
        <p style={{ marginTop: 0 }}>Drag and drop a PDF, DOCX, or TXT document here, or browse:</p>
        <FileInput
          fill
          hasSelection={selectedDocument !== null}
          text={selectedDocument ? `${selectedDocument.name} (${selectedDocument.size} bytes)` : "Choose a document..."}
          inputProps={{ accept: ".pdf,.docx,.txt" }}
          onInputChange={(event) => setSelectedDocument(event.target.files?.[0] ?? null)}
        />
      </div>

      <Button
        intent={Intent.PRIMARY}
        icon="upload"
        loading={isUploading}
        disabled={!selectedDocument || isUploading}
        text={isUploading ? "Uploading..." : "Upload"}
        onClick={() => {
          if (!selectedDocument) return;
          onUpload(selectedDocument);
          setSelectedDocument(null);
        }}
      />
      {message && (
        <Callout style={{ marginTop: 16 }} intent={message.intent} compact>
          {message.text}
        </Callout>
      )}
    </Card>
  );
}
