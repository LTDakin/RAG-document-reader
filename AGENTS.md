## AI instructions
This is a learning focused project. The sharing of knowledge with the user is the priority. If they seem to understand a concept well you don't need to explain it. But mechanisms around RAG, AI, embeddings, and framework specifics are assumed to be unknown. 

## Overview

A locally hosted application that allows a user to upload documents, extract their contents as text, generate vector embeddings using an in-process text sentence-transformer model, and query those documents using a 7B-8B parameter (4 bit) language model (LLM)

## Project Requirements
- Uploading documents (PDF, DOCX, TXT) through a drag and drop interface
- Extracting and vectorizing text from said documents
- Asking a LLM ( local to begin with )questions using retrieved document context w/ references
- Ability to delete documents to reclaim space
