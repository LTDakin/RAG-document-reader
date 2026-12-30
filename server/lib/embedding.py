from functools import lru_cache

from sentence_transformers import SentenceTransformer

### EMBEDDING MODEL
# BGE v1.5: 768 dims, 512-token max input: https://huggingface.co/BAAI/bge-base-en-v1.5
# query prefix: "Represent this sentence for searching relevant passages: ".
EMBEDDING_MODEL_NAME = "BAAI/bge-base-en-v1.5"

def load_embedding_model():
    """Runs in main on FastApi startup"""
    print(f"Loading embedding model {EMBEDDING_MODEL_NAME}...")
    _embedding_model()
    print("Embedding model ready.")

@lru_cache(maxsize=1)
def _embedding_model() -> SentenceTransformer:
    """Attempt to load model from local files first, then use hugging face"""
    try:
        return SentenceTransformer(EMBEDDING_MODEL_NAME, local_files_only=True)
    except OSError:
        # Cold cache: download once. HF does its own check/housekeeping here.
        return SentenceTransformer(EMBEDDING_MODEL_NAME)


### DOCUMENT EMBEDDING
CHUNK_CHAR_SIZE = 850
CHUNK_CHAR_OVERLAP = 170


def chunk_document(text: str) -> list[tuple[int, str]]:
    """Split text into CHUNK_CHAR_SIZE windows, returning (char_offset, chunk)."""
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

### QUERY EMBEDDING
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

### EMBEDDING HELPERS
def embed_str(text: str, query_prefix=False) -> list[float]:
    """
    Turn text into an embedding vector
    Encode will cut off chunk if its token count larger than the model supports
    """

    if query_prefix:
        text = text + QUERY_PREFIX

    return _embedding_model().encode(text).tolist()


def count_tokens(text: str) -> int:
    """Return count of model tokens in a piece of text"""
    return len(_embedding_model().tokenizer(text)["input_ids"])


def max_chunk_tokens(text: str) -> int:
    """
    Return largest token count in all document chunks
    Useful to check that chunking never exceeds embedding model's token limit,
    """
    chunks = [chunk for _, chunk in chunk_document(text)]
    if not chunks:
        return 0
    return max(count_tokens(chunk) for chunk in chunks)
