# 📄 DocWise V2 — AI-Powered Document Intelligence

**Beyond reading. Into understanding.**

DocWise V2 is an AI-powered, multi-document intelligence platform that lets users upload documents, ask natural-language questions, retrieve relevant information, and explore insights grounded in their files.

Built using **Retrieval-Augmented Generation (RAG)**, DocWise combines dense semantic retrieval, BM25 keyword search, Reciprocal Rank Fusion (RRF), and Google Gemini to deliver context-aware answers with source attribution.

<p align="center">
  <a href="https://docwise-v2-7vhmcwwqxucjpdne8rj3c6.streamlit.app/">
    <strong>🚀 Live Demo</strong>
  </a>
  &nbsp; | &nbsp;
  <a href="https://github.com/subata24/Docwise-V2">
    <strong>💻 GitHub Repository</strong>
  </a>
  &nbsp; | &nbsp;
  <a href="https://subata24-docwise-api.hf.space/docs">
    <strong>📚 API Documentation</strong>
  </a>
</p>

---

## ✨ Features

### 📁 Multi-format document ingestion
Upload and process multiple document types:

- PDF — Portable Document Format
- DOCX — Microsoft Word documents
- TXT — Plain text files
- MD — Markdown files
- PNG — Images processed through OCR

### 🔍 Hybrid information retrieval

DocWise combines two complementary retrieval techniques:

- **Dense retrieval:** Semantic similarity using HuggingFace sentence-transformer embeddings.
- **Sparse retrieval:** Keyword-based retrieval using BM25.

The results are combined using **Reciprocal Rank Fusion (RRF)** to produce a unified ranking of relevant document chunks.

### 👁️ OCR-powered image processing

Extract text from PNG images using Tesseract OCR and integrate the extracted content into the same document ingestion and retrieval pipeline.

### 💬 Conversational document Q&A

- Ask natural-language questions about uploaded documents.
- Maintain conversational context across follow-up questions.
- Retrieve relevant document information.
- Generate responses using Google Gemini.

### 📚 Multi-document intelligence

- Search across multiple uploaded documents.
- Compare information between documents.
- Retrieve relevant context from a user's document collection.

### ⚡ Asynchronous document processing

Document ingestion runs in the background, allowing users to monitor processing status and identify documents that are ready for retrieval.

### 🔐 User-specific document collections

Documents are indexed in user-specific ChromaDB collections to scope retrieval to the corresponding user's document library.

### 📌 Source attribution

Responses include source-document information to help users identify where retrieved information originated.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Streamlit Frontend] -->|HTTP Requests| B[FastAPI Backend]

    B --> C[Document Ingestion]
    B --> D[RAG Retrieval Pipeline]

    C --> E[PDF / DOCX / TXT / MD]
    C --> F[PNG OCR - Tesseract]

    E --> G[Text Extraction]
    F --> G

    G --> H[Text Chunking]
    H --> I[HuggingFace Embeddings]
    I --> J[ChromaDB]

    D --> K[Dense Retrieval]
    D --> L[BM25 Retrieval]

    J --> K

    K --> M[Reciprocal Rank Fusion]
    L --> M

    M --> N[Retrieved Context]
    N --> O[Google Gemini]
    O --> P[Answer with Source Attribution]

    B --> Q[PostgreSQL - Neon]
    Q --> R[Document Metadata and Status]
```

### Document ingestion workflow

1. User uploads a document through the Streamlit interface.
2. FastAPI receives the file and creates its document record.
3. Background processing starts.
4. The appropriate loader extracts document content.
5. PNG files are processed using Tesseract OCR.
6. Extracted content is split into manageable chunks.
7. HuggingFace generates vector embeddings.
8. Chunks and metadata are indexed in ChromaDB.
9. PostgreSQL records the document's processing status.

### Retrieval workflow

1. User submits a natural-language question.
2. Dense retrieval identifies semantically relevant chunks.
3. BM25 retrieves keyword-relevant chunks.
4. Reciprocal Rank Fusion combines the results.
5. Retrieved context is passed to Google Gemini.
6. Gemini generates a context-grounded response with source information.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend API | FastAPI |
| Language | Python 3.11 |
| LLM | Google Gemini |
| RAG Framework | LangChain |
| Embedding Model | all-MiniLM-L6-v2 |
| Embedding Integration | HuggingFace |
| Vector Database | ChromaDB |
| Keyword Retrieval | BM25 |
| Hybrid Ranking | Reciprocal Rank Fusion |
| Relational Database | PostgreSQL (Neon) |
| ORM | SQLAlchemy |
| PDF Processing | PyPDF |
| DOCX Processing | Docx2txt |
| Image OCR | Tesseract + Pytesseract |
| Containerization | Docker |
| Deployment | Streamlit Community Cloud + Hugging Face Spaces |

---

## 📂 Project Structure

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
├── docker-compose.yml
└── .gitignore
```

---

## 🚀 Live Deployment

DocWise V2 is deployed using separate frontend and backend services.

| Service | Platform | Link |
|---|---|---|
| Frontend | Streamlit Community Cloud | [Open DocWise V2](https://docwise-v2-7vhmcwwqxucjpdne8rj3c6.streamlit.app/) |
| Backend API | Hugging Face Spaces | [API endpoint](https://subata24-docwise-api.hf.space) |
| Interactive API docs | FastAPI / Swagger | [Explore API](https://subata24-docwise-api.hf.space/docs) |
| Source code | GitHub | [Docwise-V2](https://github.com/subata24/Docwise-V2) |

### Deployment architecture

- Streamlit provides the interactive document workspace.
- FastAPI handles uploads, ingestion, retrieval, and chat requests.
- Neon PostgreSQL stores document metadata.
- ChromaDB manages vector representations.
- Google Gemini powers response generation.
- Tesseract OCR extracts text from image uploads.

**Storage note:** The current Hugging Face Docker configuration uses `/tmp` for ChromaDB and uploaded files. These are temporary locations and may not survive container restarts. Persistent storage is a future deployment improvement.

---

## 💻 Run Locally

### Prerequisites

- Python 3.11+
- Git
- PostgreSQL database (Neon can be used)
- Google Gemini API key
- Tesseract OCR installed for PNG processing

### 1. Clone the repository

```bash
git clone https://github.com/subata24/Docwise-V2.git

cd Docwise-V2
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
python -m venv venv

.\venv\Scripts\Activate.ps1
```

**Linux / macOS**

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

CHROMA_PERSIST_DIR=./chroma_db
UPLOAD_DIR=./uploads
```

Keep your API keys and database credentials private. Never commit your `.env` file.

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

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

The frontend should connect to the backend at:

```text
http://127.0.0.1:8000
```

For a different backend address, configure the `API_URL` environment variable or Streamlit secret.

---

## 🔬 Engineering Highlights

| Engineering Area | Implementation |
|---|---|
| Modular ingestion | Separate loaders, chunking, and indexing |
| Multi-format support | PDF, DOCX, TXT, MD, PNG |
| OCR | Tesseract-based text extraction |
| Embeddings | HuggingFace sentence-transformers |
| Semantic search | Dense retrieval |
| Keyword search | BM25 |
| Hybrid retrieval | Dense + sparse retrieval |
| Ranking | Reciprocal Rank Fusion |
| Vector storage | User-specific ChromaDB collections |
| Conversational context | Window-based conversational memory |
| Background processing | Asynchronous ingestion |
| Metadata persistence | PostgreSQL + SQLAlchemy |

---

## 🆚 V1 vs V2

| Area | DocWise V1 | DocWise V2 |
|---|---|---|
| Document formats | PDF | PDF, DOCX, TXT, MD, PNG |
| Image processing | Not available | OCR ingestion |
| Ingestion architecture | Simpler pipeline | Modular ingestion |
| Embeddings | Previous embedding setup | HuggingFace embeddings |
| Retrieval | Dense/MMR | Dense + BM25 |
| Ranking | Similarity-based | Reciprocal Rank Fusion |
| Search | Document retrieval | Hybrid cross-document retrieval |
| Backend organization | Less modular | Separate ingestion and retrieval modules |
| Frontend | Original interface | Modernized Streamlit dashboard |

---

## 📌 Development Status

**DocWise V2 — Deployed and actively maintained.**

Implemented milestones include:

- Multi-format document ingestion.
- OCR-based PNG processing.
- Modular ingestion architecture.
- HuggingFace embeddings.
- Dense and sparse retrieval.
- Reciprocal Rank Fusion.
- Conversational document Q&A.
- Source attribution.
- Modernized Streamlit frontend.
- Live frontend and backend deployment.

Further improvements include persistent vector and file storage, expanded evaluation, and additional end-to-end testing.

---

## 👩‍💻 Author

**Subata Khan**

AI Developer | LLM Applications | Document Intelligence

GitHub: [@subata24](https://github.com/subata24)

---

*Building practical AI systems for intelligent document workflows.*