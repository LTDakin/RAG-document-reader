import { useEffect, useState } from "react";
import { Intent } from "@blueprintjs/core";
import { deleteDocument, listDocuments, uploadDocument } from "./api/documents";
import { ChatWindow } from "./components/ChatWindow";
import { ControlPanel } from "./components/ControlPanel";
import { DocumentViewer } from "./components/DocumentViewer";
import type { DocumentSummary, StatusMessage } from "./types";

function App() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [uploadingName, setUploadingName] = useState<string | null>(null);
  const [lastUploadedId, setLastUploadedId] = useState<number | null>(null);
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
    setUploadingName(document.name);
    setLastUploadedId(null);
    setMessage(null);
    try {
      const data = await uploadDocument(document);
      setLastUploadedId(data.id);
      setMessage({
        text: `Uploaded "${data.original_name}".`,
        intent: Intent.SUCCESS,
      });
      await loadDocuments();
    } catch (err: unknown) {
      setMessage({
        text: err instanceof Error ? err.message : "Upload failed",
        intent: Intent.DANGER,
      });
    } finally {
      setUploadingName(null);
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
    <div className="app-layout">
      <div className="column-document">
        <DocumentViewer />
      </div>
      <div className="column-chat">
        <ChatWindow />
      </div>
      <div className="column-controls">
        <ControlPanel
          documents={documents}
          uploadingName={uploadingName}
          lastUploadedId={lastUploadedId}
          deletingId={deletingId}
          message={message}
          onUpload={(document) => void uploadDocumentAndRefresh(document)}
          onDelete={(id) => void handleDelete(id)}
        />
      </div>
    </div>
  );
}

export default App;
