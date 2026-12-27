from functools import lru_cache

from sentence_transformers import SentenceTransformer

CHUNK_CHAR_SIZE = 850
CHUNK_CHAR_OVERLAP = 170

# BGE v1.5: 768 dims, 512-token max input: https://huggingface.co/BAAI/bge-base-en-v1.5
# query prefix: "Represent this sentence for searching relevant passages: ".
EMBEDDING_MODEL_NAME = "BAAI/bge-base-en-v1.5"

def load_embedding_model():
    """Load the model into memory (huggingface_hub shows download progress)."""
    print(f"Loading embedding model {EMBEDDING_MODEL_NAME}...")
    _embedding_model()
    print("Embedding model ready.")


@lru_cache(maxsize=1)
def _embedding_model() -> SentenceTransformer:
    """Load the model once per process so it stays in memory between requests."""
    return _load_model()


def _load_model() -> SentenceTransformer:
    """Use the local cache when we have it, so only a cold cache hits the Hub.

    Without this, every process start re-queries the Hub for a model that is
    already on disk, which is what produces the unauthenticated-request warning.
    """
    try:
        return SentenceTransformer(EMBEDDING_MODEL_NAME, local_files_only=True)
    except OSError:
        # Cold cache: download once. HF does its own check/housekeeping here.
        return SentenceTransformer(EMBEDDING_MODEL_NAME)


def chunk_document(text: str) -> list[tuple[int, str]]:
    """Split text into overlapping windows, returning (char_offset, chunk).

    Each window is CHUNK_CHAR_SIZE characters. The next window starts
    CHUNK_CHAR_SIZE - CHUNK_CHAR_OVERLAP characters later, so neighbouring
    chunks share some text and ideas spanning a boundary aren't lost.
    """
    if not text.strip():
        return []

    step = CHUNK_CHAR_SIZE - CHUNK_CHAR_OVERLAP
    chunks: list[tuple[int, str]] = []
    for offset in range(0, len(text), step):
        chunk = text[offset : offset + CHUNK_CHAR_SIZE]
        chunks.append((offset, chunk))
        # Stop once this window reaches the end of the text.
        if offset + CHUNK_CHAR_SIZE >= len(text):
            break
    return chunks


def embed_chunk(chunk: str) -> list[float]:
    """Turn one piece of text into an embedding vector (a list of floats)."""
    return _embedding_model().encode(chunk).tolist()


def count_tokens(text: str) -> int:
    """Return how many model tokens a piece of text contains."""
    return len(_embedding_model().tokenizer(text)["input_ids"])


def max_chunk_tokens(text: str) -> int:
    """Return the largest token count among the chunks of a document.

    Useful to check that chunking never exceeds BGE's 512-token limit,
    since encode() silently truncates anything past it.
    """
    chunks = [chunk for _, chunk in chunk_document(text)]
    if not chunks:
        return 0
    return max(count_tokens(chunk) for chunk in chunks)
