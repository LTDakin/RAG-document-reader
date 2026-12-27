import { useEffect, useState } from "react";
import { H1, Intent } from "@blueprintjs/core";
import { deleteDocument, listDocuments, uploadDocument } from "./api/documents";
import { DocumentList } from "./components/DocumentList";
import { DocumentUpload } from "./components/DocumentUpload";
import type { DocumentSummary, StatusMessage } from "./types";

function App() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [deletingId, setDeletingId] = useState<number | null>(null);
  const [message, setMessage] = useState<StatusMessage | null>(null);

  async function loadDocuments() {
    setDocuments(await listDocuments());
  }

  useEffect(() => {
    let cancelled = false;
    listDocuments()
      .then((docs) => {
        if (!cancelled) setDocuments(docs);
      })
      .catch((err: unknown) => {
        if (!cancelled)
          setMessage({
            text: err instanceof Error ? err.message : "Failed to load documents",
            intent: Intent.DANGER,
          });
      });
    return () => {
      cancelled = true;
    };
  }, []);

  async function uploadDocumentAndRefresh(document: File) {
    setIsUploading(true);
    setMessage(null);
    try {
      const data = await uploadDocument(document);
      setMessage({
        text: `Uploaded "${data.original_name}" (extracted ${data.text_length} characters).`,
        intent: Intent.SUCCESS,
      });
      await loadDocuments();
    } catch (err: unknown) {
      setMessage({
        text: err instanceof Error ? err.message : "Upload failed",
        intent: Intent.DANGER,
      });
    } finally {
      setIsUploading(false);
    }
  }

  async function handleDelete(id: number) {
    setDeletingId(id);
    setMessage(null);
    try {
      await deleteDocument(id);
      setDocuments((docs) => docs.filter((doc) => doc.id !== id));
    } catch (err: unknown) {
      setMessage({
        text: err instanceof Error ? err.message : "Delete failed",
        intent: Intent.DANGER,
      });
    } finally {
      setDeletingId(null);
    }
  }

  return (
    <div style={{ maxWidth: 960, margin: "0 auto", padding: 24 }}>
      <H1>RAG Document Reader</H1>
      <p className="bp6-text-muted">
        Upload a document to save it on disk and extract its text into the database.
      </p>

      <DocumentUpload
        isUploading={isUploading}
        message={message}
        onUpload={(document) => void uploadDocumentAndRefresh(document)}
      />
      <DocumentList
        documents={documents}
        deletingId={deletingId}
        onDelete={(id) => void handleDelete(id)}
      />
    </div>
  );
}

export default App;
