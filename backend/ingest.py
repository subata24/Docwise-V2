import os
from pathlib import Path

from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from backend.ingestion.loaders import load_document
from backend.ingestion.chunker import split_documents
from backend.ingestion.pipeline import index_documents
from dotenv import load_dotenv

load_dotenv()

EMBED_MODEL = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
CHROMA_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")


def ingest_document(file_path: str, doc_id: str, user_id: str) -> dict:
    extension = Path(file_path).suffix.lower()

    raw_docs = load_document(file_path)

    chunks = split_documents(raw_docs)

    for chunk in chunks:
        chunk.metadata.update({
            "doc_id": doc_id,
            "user_id": user_id,
            "source": Path(file_path).name,
            "file_type": extension.lstrip(".")
        })

    index_documents(chunks, user_id)

    return {
        "doc_id": doc_id,
        "chunks_added": len(chunks),
        "pages": len(raw_docs) if extension == ".pdf" else None
    }


def get_vectorstore(user_id: str) -> Chroma:
    return Chroma(
        collection_name=f"user_{user_id}",
        embedding_function=EMBED_MODEL,
        persist_directory=CHROMA_DIR
    )