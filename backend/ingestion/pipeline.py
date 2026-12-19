
import os

from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma

CHROMA_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")


def index_documents(
    chunks: list[Document],
    user_id: str
) -> None:
    if not chunks:
        raise ValueError("No document chunks available for indexing")

    from backend.ingest import get_vectorstore

    vectorstore = get_vectorstore(user_id)

    vectorstore.add_documents(chunks)