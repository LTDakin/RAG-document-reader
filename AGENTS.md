## AI instructions
- This is a learning focused project. The sharing of knowledge with the user is the priority. - If they seem to understand a concept well you don't need to explain it. But mechanisms around RAG, AI, embeddings, and framework specifics are assumed to be unknown. 
- Match the user's comment style from server/lib/embedding.py: plain, matter-of-fact, rough and unpolished, never chatty or fawning; one short sentence or clause per comment, or a two-to-three-line docstring (an imperative summary line, then a second line stating a gotcha or purpose); talk about what the code does to the data (inputs, outputs, units, limits, defaults, offset/window mechanics), specific gotchas (truncation, cache behavior), or concrete references (model dims, token limits, URLs), naming real identifiers like CHUNK_CHAR_SIZE in CAPS, favoring em-dash-free fragments over full prose, skipping articles and periods when brevity wins, and never restating the obvious line-by-line.
- Label logical business units with ### HEADING comments similar to server/lib/embedding.py

## Overview

A locally hosted application that allows a user to upload documents, extract their contents as text, generate vector embeddings using an in-process text sentence-transformer model, and query those documents using a 7B-8B parameter (4 bit) language model (LLM)

## Project Requirements
- Uploading documents (PDF, DOCX, TXT) through a drag and drop interface
- Extracting and vectorizing text from said documents
- Asking a LLM ( local to begin with )questions using retrieved document context w/ references
- Ability to delete documents to reclaim space
