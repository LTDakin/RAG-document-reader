import { Card, H3 } from "@blueprintjs/core";

// Placeholder until document display is wired up.
export function DocumentViewer() {
  return (
    <Card className="document-column">
      <H3 style={{ marginTop: 0 }}>Original document</H3>
      <p className="bp6-text-muted">Select a document to view its contents here.</p>
    </Card>
  );
}
