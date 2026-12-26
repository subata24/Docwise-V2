---
title: DocWise V2
emoji: 📄
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

<div align="center">

<img src="https://img.shields.io/badge/DocWise-V2%20Document%20Intelligence-0F6E56?style=for-the-badge&logoColor=white" alt="DocWise"/>

# DocWise V2 — Hybrid Multi-Document RAG

**Upload documents. Ask questions. Retrieve relevant answers with source attribution.**

[![GitHub](https://img.shields.io/badge/GitHub-DocWise%20V2-181717?style=flat-square&logo=github)](https://github.com/subata24/Docwise-V2)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io)
[![PostgreSQL](https://img.shields.io/badge/Database-Neon-336791?style=flat-square&logo=postgresql&logoColor=white)](https://neon.tech)
[![LangChain](https://img.shields.io/badge/RAG-LangChain-1C3C3C?style=flat-square)](https://www.langchain.com)

</div>

---

## Overview

DocWise V2 is an AI-powered document intelligence application that allows users to upload multiple documents and interact with their contents through natural-language questions.

Built around a Retrieval-Augmented Generation (RAG) architecture, it combines dense semantic retrieval with sparse keyword-based retrieval to improve document search.

Unlike a basic PDF chatbot, DocWise V2 supports multiple document formats, OCR-based image ingestion, hybrid retrieval, conversational memory, and cross-document search.

The project focuses on building a modular document ingestion and retrieval pipeline that can support more flexible document intelligence workflows.

## Features

### 📄 Multi-format document ingestion

Upload and process different document formats:

- PDF
- DOCX
- TXT
- Markdown (MD)
- PNG images through OCR

Documents are loaded, split into manageable chunks, enriched with metadata, and indexed for retrieval.

### 👁️ OCR-based image ingestion

Extract text from PNG images using Tesseract OCR, allowing image-based documents to enter the same retrieval pipeline as text documents.

### 🔎 Hybrid retrieval

Combines two retrieval approaches:

- **Dense retrieval:** Semantic similarity using HuggingFace sentence-transformer embeddings.
- **Sparse retrieval:** BM25 keyword-based search.

The results are combined using **Reciprocal Rank Fusion (RRF)** to produce a unified ranking.

### 💬 Conversational RAG

Ask questions about uploaded documents and continue the conversation with contextual follow-up questions.

Conversation memory helps preserve relevant context between turns.

### 📚 Cross-document search

Search across a user's document collection instead of restricting retrieval to a single document.

### 📊 Document comparison

Compare information across multiple documents and identify relevant similarities and differences.

### ⚡ Asynchronous ingestion

Document processing runs through a background ingestion workflow. Upload status is tracked so users can check when documents are ready for retrieval.

### 🔐 Per-user document isolation

Documents are indexed in user-specific ChromaDB collections, keeping retrieval scoped to the corresponding user's document library.

### 📌 Source attribution

Retrieved content carries document metadata, including source and document identifiers, to support source-aware responses.

---

## Architecture

```text
                  STREAMLIT FRONTEND
          Upload | Chat | Search | Compare
                         |
                         | HTTP
                         v
                   FASTAPI BACKEND
                         |
             +-----------+-----------+
             |                       |
             v                       v
       INGESTION PIPELINE        RAG PIPELINE
             |                       |
      +------+-------+         +-----+------+
      |      |       |         |            |
     PDF   DOCX    TXT/MD     Dense        BM25
      |      |       |       Retrieval   Retrieval
      |      |       |         |            |
      |     PNG OCR  |         +-----+------+
      |      |       |               |
      +------+-------+               v
             |                 Reciprocal Rank
             v                    Fusion
       Document Loader                |
             |                        v
             v                 Retrieved Context
       Text Chunking                  |
             |                        v
             v                 Gemini LLM
       HuggingFace                     |
       Embeddings                      v
             |                  Answer Generation
             v                        |
         ChromaDB                      v
      Vector Storage              Source-aware
                                  Response
             |
             v
       PostgreSQL (Neon)
       Document Metadata
       and Processing Status
```

### Ingestion workflow

1. A user uploads a supported document through the frontend.
2. FastAPI receives the file and creates a document record.
3. A background task processes the uploaded document.
4. The appropriate loader extracts its content. PNG files use OCR.
5. Extracted content is divided into chunks.
6. HuggingFace embeddings are generated for the chunks.
7. Chunks and metadata are indexed in the user's ChromaDB collection.
8. The document record is updated with its processing status.

### Retrieval workflow

1. The user submits a natural-language question.
2. Dense retrieval searches for semantically relevant chunks.
3. BM25 retrieves keyword-relevant chunks.
4. Reciprocal Rank Fusion combines the retrieval results.
5. Relevant context is passed to the Gemini language model.
6. The model generates a response grounded in the retrieved context.

---

## Technology stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend API | FastAPI |
| Programming language | Python 3.11 |
| Relational database | PostgreSQL (Neon) |
| ORM | SQLAlchemy |
| LLM | Google Gemini |
| RAG framework | LangChain |
| Embedding model | all-MiniLM-L6-v2 |
| Embedding integration | HuggingFace |
| Vector database | ChromaDB |
| Sparse retrieval | BM25 |
| Hybrid ranking | Reciprocal Rank Fusion |
| PDF processing | PyPDF |
| DOCX processing | Docx2txt |
| Image OCR | Tesseract + Pytesseract |
| Containerization | Docker |

---

## Project structure

```text
Docwise-V2/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── ingest.py
│   ├── rag.py
│   │
│   ├── ingestion/
│   │   ├── loaders.py
│   │   ├── chunker.py
│   │   └── pipeline.py
│   │
│   └── retrieval/
│       ├── dense.py
│       ├── sparse.py
│       └── hybrid.py
│
├── frontend/
│   └── app.py
│
├── requirements.txt
├── Dockerfile
└── .gitignore
```

---

## Getting started locally

### Prerequisites

- Python 3.11+
- Git
- PostgreSQL database (Neon can be used)
- Google Gemini API key
- Tesseract OCR installed separately for PNG processing

### 1. Clone the repository

```bash
git clone https://github.com/subata24/Docwise-V2.git
cd Docwise-V2
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_google_api_key
GOOGLE_MODEL=gemini-3.1-flash-lite

DATABASE_URL=your_postgresql_connection_string

CHROMA_DIR=./chroma_db
UPLOAD_DIR=./uploads
```

Use your actual Neon PostgreSQL connection string for `DATABASE_URL`.

Keep API keys and database credentials private. Do not commit your `.env` file.

### 5. Start the backend

From the project root:

```bash
uvicorn backend.main:app --reload --port 8000
```

Open the interactive API documentation:

```text
http://localhost:8000/docs
```

### 6. Start the frontend

In another terminal, activate the virtual environment and run:

```bash
streamlit run frontend/app.py
```

Make sure the frontend's API URL points to your running FastAPI backend.

---

## Engineering highlights

| Engineering area | Implementation |
|---|---|
| Modular ingestion | Separate loaders, chunking, and indexing modules |
| Multiple file formats | PDF, DOCX, TXT, MD, PNG |
| OCR | Tesseract-based image text extraction |
| Semantic retrieval | HuggingFace sentence-transformer embeddings |
| Keyword retrieval | BM25 |
| Hybrid search | Dense + sparse retrieval |
| Result fusion | Reciprocal Rank Fusion |
| Vector storage | User-specific ChromaDB collections |
| Conversation context | Window-based conversational memory |
| Background processing | Asynchronous document ingestion |
| Metadata persistence | PostgreSQL with SQLAlchemy |

## V1 → V2 improvements

| Area | V1 | V2 |
|---|---|---|
| Document formats | PDF | PDF, DOCX, TXT, MD, PNG |
| Image processing | Not available | OCR ingestion |
| Ingestion architecture | Simpler ingestion flow | Modular ingestion pipeline |
| Embeddings | Previous embedding setup | HuggingFace sentence-transformers |
| Retrieval | Dense/MMR retrieval | Dense + BM25 hybrid retrieval |
| Ranking | Similarity-based retrieval | Reciprocal Rank Fusion |
| Document search | Semantic search | Hybrid cross-document search |
| Backend organization | Less modular | Separate ingestion and retrieval modules |

---

## Current development status

**V2 development milestone reached.**

The core ingestion, embedding, and hybrid retrieval features have been implemented. The project is maintained on the `v2-development` branch.

V2 is currently a development build; deployment and full end-to-end verification remain separate steps.

---

## Author

**Subata Khan**  
AI Developer | LLM Applications | Document Intelligence

[![GitHub](https://img.shields.io/badge/GitHub-subata24-181717?style=flat-square&logo=github)](https://github.com/subata24)

---

<div align="center">

*Building practical AI systems for intelligent document workflows.*

</div>
