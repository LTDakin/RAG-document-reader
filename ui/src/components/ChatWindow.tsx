import { useState } from "react";
import { Button, Callout, Card, H3, Intent, Spinner, Tag, TextArea } from "@blueprintjs/core";
import { queryQuestion } from "../api/query";
import type { QueryMatch, QueryResponse } from "../types";

// One user question and the server's response for it.
type ChatExchange = {
  id: number;
  question: string;
  response: QueryResponse | null;
  error: string | null;
  pending: boolean;
};

export function ChatWindow() {
  const [draft, setDraft] = useState("");
  const [exchanges, setExchanges] = useState<ChatExchange[]>([]);
  const [nextId, setNextId] = useState(1);
  const [inFlight, setInFlight] = useState(false);

  async function handleSubmit() {
    const question = draft.trim();
    if (!question || inFlight) return;

    const id = nextId;
    setNextId(id + 1);
    setDraft("");
    setInFlight(true);
    // Newest exchange goes first so older ones get pushed down.
    setExchanges((prev) => [
      { id, question, response: null, error: null, pending: true },
      ...prev,
    ]);

    try {
      const response = await queryQuestion(question);
      setExchanges((prev) =>
        prev.map((item) =>
          item.id === id ? { ...item, response, pending: false } : item,
        ),
      );
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Query failed";
      setExchanges((prev) =>
        prev.map((item) =>
          item.id === id ? { ...item, error: message, pending: false } : item,
        ),
      );
    } finally {
      setInFlight(false);
    }
  }

  return (
    <div className="chat-column">
      <Card className="chat-composer">
        <H3 style={{ marginTop: 0 }}>Ask your documents</H3>
        <div style={{ display: "flex", gap: 8, alignItems: "flex-start" }}>
          <TextArea
            fill
            autoResize
            rows={2}
            placeholder="Type a question..."
            value={draft}
            disabled={inFlight}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                void handleSubmit();
              }
            }}
            style={{ resize: "vertical" }}
          />
          <Button
            intent={Intent.PRIMARY}
            icon="send-message"
            loading={inFlight}
            disabled={draft.trim().length === 0 || inFlight}
            onClick={() => void handleSubmit()}
          >
            Send
          </Button>
        </div>
      </Card>

      <div className="chat-transcript">
        {exchanges.length === 0 && (
          <p className="bp6-text-muted">Ask a question to search the uploaded documents.</p>
        )}
        {exchanges.map((item) => (
          <div key={item.id} className="chat-exchange">
            <Card className="chat-question">{item.question}</Card>
            {item.pending && (
              <Card className="chat-reply">
                <Spinner size={16} /> <span className="bp6-text-muted">Searching...</span>
              </Card>
            )}
            {item.error !== null && (
              <Callout intent={Intent.DANGER} compact title="Request failed">
                {item.error}
              </Callout>
            )}
            {item.response !== null && (
              <>
                {item.response.matches.length === 0 ? (
                  <Callout intent={Intent.WARNING} compact icon="search">
                    No relevant matches found
                  </Callout>
                ) : (
                  item.response.matches.map((match) => (
                    <MatchBlock key={match.chunk_id} match={match} />
                  ))
                )}
              </>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function MatchBlock({ match }: { match: QueryMatch }) {
  return (
    <Card className="chat-reply">
      <div className="chat-reply-source">
        <Tag minimal intent={Intent.PRIMARY} icon="document">
          {match.document_name}
        </Tag>
        <span className="bp6-text-muted">
          char {match.char_offset} &middot; score {match.score.toFixed(2)}
        </span>
      </div>
      <div style={{ whiteSpace: "pre-wrap" }}>{match.text}</div>
    </Card>
  );
}
