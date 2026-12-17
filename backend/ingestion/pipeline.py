
import os

from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings


EMBED_MODEL = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

CHROMA_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")


def index_documents(
    chunks: list[Document],
    user_id: str
) -> None:
    if not chunks:
        raise ValueError("No document chunks available for indexing")

    vectorstore = Chroma(
        collection_name=f"user_{user_id}",
        embedding_function=EMBED_MODEL,
        persist_directory=CHROMA_DIR
    )

    vectorstore.add_documents(chunks)
