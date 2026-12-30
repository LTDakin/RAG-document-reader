import { Button, Callout, Card, H3, Icon, Intent } from "@blueprintjs/core";
import type { DocumentSummary, StatusMessage } from "../types";
import { fileExtension, formatBytes } from "../format";
import { DocumentUpload } from "./DocumentUpload";

type ControlPanelProps = {
  documents: DocumentSummary[];
  uploadingName: string | null;
  lastUploadedId: number | null;
  deletingId: number | null;
  message: StatusMessage | null;
  onUpload: (document: File) => void;
  onDelete: (id: number) => void;
};

export function ControlPanel({
  documents,
  uploadingName,
  lastUploadedId,
  deletingId,
  message,
  onUpload,
  onDelete,
}: ControlPanelProps) {
  const isUploading = uploadingName !== null;
  return (
    <div className="control-column">
      <Card>
        <H3 style={{ marginTop: 0 }}>Uploaded files</H3>
        {documents.length === 0 && !isUploading ? (
          <div className="control-empty">
            <Icon icon="folder-open" size={20} className="bp6-text-muted" />
            <span className="bp6-text-muted">No documents yet — upload one below.</span>
          </div>
        ) : (
          <ul className="control-file-list">
            {uploadingName !== null && (
              <li className="control-file-row">
                <Icon icon="document" className="bp6-text-muted" />
                <span className="control-file-name bp6-text-muted" title={uploadingName}>
                  {uploadingName}
                </span>
                <span className="control-file-meta">Uploading...</span>
              </li>
            )}
            {documents.map((doc) => {
              const extension = fileExtension(doc.original_name);
              return (
                <li
                  key={doc.id}
                  className={`control-file-row${doc.id === lastUploadedId ? " control-file-row-new" : ""}`}
                >
                  <Icon icon="document" className="bp6-text-muted" />
                  <div className="control-file-text">
                    <span className="control-file-name" title={doc.original_name}>
                      {doc.original_name}
                    </span>
                    <span className="control-file-meta">
                      {extension && <>{extension.toUpperCase()} &middot; </>}
                      {formatBytes(doc.size_bytes)} &middot; {doc.text_length.toLocaleString()} chars
                    </span>
                  </div>
                  <Button
                    minimal
                    small
                    className="control-file-delete"
                    intent={Intent.DANGER}
                    icon="trash"
                    loading={deletingId === doc.id}
                    disabled={deletingId !== null}
                    onClick={() => onDelete(doc.id)}
                  />
                </li>
              );
            })}
          </ul>
        )}
        {message && (
          <Callout style={{ marginTop: 12 }} intent={message.intent} compact>
            {message.text}
          </Callout>
        )}
      </Card>
      <DocumentUpload
        isUploading={isUploading}
        onUpload={onUpload}
      />
    </div>
  );
}
