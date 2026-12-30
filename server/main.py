from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from config import settings
from db import get_db
from lib import embedding
from services import document as document_service
from services import health as health_service
from services import query as query_service


### FASTAPI SERVER CONFIG
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup:

    # make sure the folder for original uploaded documents exists.
    settings.upload_dir.mkdir(parents=True, exist_ok=True)

    # Preload the model into memory
    embedding.load_embedding_model()

    yield
    # Shutdown: nothing to clean up.


app = FastAPI(lifespan=lifespan)

# The UI runs on a different origin (localhost:3000) than the API (localhost:8000).
# Browsers block cross-origin requests unless the server allows them with CORS headers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

### ENDPOINTS
@app.get("/health")
async def health():
    db_ok = await health_service.check_db_connection()
    if db_ok:
        return {"status": "healthy", "database": "connected"}
    return JSONResponse(
        status_code=503,
        content={"status": "unhealthy", "database": "disconnected"},
    )

## DOCUMENTS
@app.post("/documents")
async def upload_document(
    file: Annotated[UploadFile, File()],
    db: Annotated[AsyncSession, Depends(get_db)],
    nickname: Annotated[str | None, Form()] = None,
):
    """Upload a document, save the original document to disk, and extract its text."""
    document = await document_service.add(upload=file, db=db, nickname=nickname)
    return document_service.summary(document)


@app.get("/documents")
async def list_documents(db: Annotated[AsyncSession, Depends(get_db)]):
    documents = await document_service.get_all(db=db)
    return {"documents": [document_service.summary(doc) for doc in documents]}


@app.get("/documents/{document_id}")
async def get_document(document_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    document = await document_service.get(db=db, document_id=document_id)
    return {**document_service.summary(document), "text": document.text}


@app.delete("/documents/{document_id}")
async def delete_document(
    document_id: int, db: Annotated[AsyncSession, Depends(get_db)]
):
    return await document_service.delete(db=db, document_id=document_id)


## QUERIES
@app.post("/query")
async def query(query_text: str, db: Annotated[AsyncSession, Depends(get_db)]):
    if not query_text:
        return JSONResponse(
            status_code=400,
            content={
                "error": "No query text",
            },
        )
    return await query_service.get_answer(question=query_text, db=db)
