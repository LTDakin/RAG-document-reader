import { useState } from "react";
import { Card, FileInput, Icon, Spinner } from "@blueprintjs/core";

type DocumentUploadProps = {
  isUploading: boolean;
  onUpload: (document: File) => void;
};

export function DocumentUpload({ isUploading, onUpload }: DocumentUploadProps) {
  const [isDragging, setIsDragging] = useState(false);

  function startUpload(document: File | null | undefined) {
    if (!document || isUploading) return;
    onUpload(document);
  }

  function handleDrop(event: React.DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setIsDragging(false);
    startUpload(event.dataTransfer.files[0]);
  }

  return (
    <Card style={{ margin: 0 }}>
      <div
        className={`control-dropzone${isDragging ? " control-dropzone-active" : ""}`}
        onDragOver={(event) => {
          event.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
      >
        {isUploading ? (
          <div className="control-dropzone-content">
            <Spinner size={16} />
            <span className="bp6-text-muted">Uploading...</span>
          </div>
        ) : (
          <>
            <div className="control-dropzone-content">
              <Icon icon={isDragging ? "cloud-download" : "cloud-upload"} size={20} className="bp6-text-muted" />
              <p style={{ margin: 0 }}>
                {isDragging ? "Drop to upload" : "Drag and drop a PDF, DOCX, or TXT document here"}
              </p>
            </div>
            <FileInput
              text="Choose a document..."
              inputProps={{ accept: ".pdf,.docx,.txt" }}
              disabled={isUploading}
              onInputChange={(event) => {
                startUpload(event.target.files?.[0]);
                // Clear so picking the same file again still fires onChange.
                event.target.value = "";
              }}
            />
          </>
        )}
      </div>
    </Card>
  );
}
