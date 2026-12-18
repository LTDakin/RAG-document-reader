import { Button, Card, H3, HTMLTable, Intent, NonIdealState } from "@blueprintjs/core";
import type { DocumentSummary } from "../types";

type DocumentListProps = {
  documents: DocumentSummary[];
  deletingId: number | null;
  onDelete: (id: number) => void;
};

export function DocumentList({ documents, deletingId, onDelete }: DocumentListProps) {
  return (
    <Card>
      <H3 style={{ marginTop: 0 }}>Documents</H3>
      {documents.length === 0 ? (
        <NonIdealState icon="document" title="No documents uploaded yet" />
      ) : (
        <HTMLTable striped interactive style={{ width: "100%" }}>
          <thead>
            <tr>
              <th>Filename</th>
              <th>Size (bytes)</th>
              <th>Characters</th>
              <th>Uploaded</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {documents.map((doc) => (
              <tr key={doc.id}>
                <td>
                  <strong>{doc.original_filename}</strong>
                </td>
                <td>{doc.size_bytes}</td>
                <td>{doc.text_length}</td>
                <td>{new Date(doc.created_at).toLocaleString()}</td>
                <td>
                  <Button
                    minimal
                    intent={Intent.DANGER}
                    icon="trash"
                    loading={deletingId === doc.id}
                    disabled={deletingId !== null}
                    onClick={() => onDelete(doc.id)}
                  />
                </td>
              </tr>
            ))}
          </tbody>
        </HTMLTable>
      )}
    </Card>
  );
}
