import { Button, Card, H3, Intent } from "@blueprintjs/core";
import type { DocumentSummary, StatusMessage } from "../types";
import { DocumentUpload } from "./DocumentUpload";

type ControlPanelProps = {
  documents: DocumentSummary[];
  isUploading: boolean;
  deletingId: number | null;
  message: StatusMessage | null;
  onUpload: (document: File) => void;
  onDelete: (id: number) => void;
};

export function ControlPanel({
  documents,
  isUploading,
  deletingId,
  message,
  onUpload,
  onDelete,
}: ControlPanelProps) {
  return (
    <div className="control-column">
      <DocumentUpload
        isUploading={isUploading}
        message={message}
        onUpload={onUpload}
      />
      <Card>
        <H3 style={{ marginTop: 0 }}>Uploaded files</H3>
        {documents.length === 0 ? (
          <p className="bp6-text-muted">No documents uploaded yet.</p>
        ) : (
          <ul className="control-file-list">
            {documents.map((doc) => (
              <li key={doc.id} className="control-file-row">
                <span className="control-file-name" title={doc.original_name}>
                  {doc.original_name}
                </span>
                <Button
                  minimal
                  small
                  intent={Intent.DANGER}
                  icon="trash"
                  loading={deletingId === doc.id}
                  disabled={deletingId !== null}
                  onClick={() => onDelete(doc.id)}
                />
              </li>
            ))}
          </ul>
        )}
      </Card>
    </div>
  );
}
