from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document

from backend.ingest import get_vectorstore


def get_sparse_retriever(
    user_id: str,
    doc_ids: list[str] | None = None,
    k: int = 5
):
    vectorstore = get_vectorstore(user_id)

    where = None

    if doc_ids:
        where = {
            "doc_id": {
                "$in": doc_ids
            }
        }

    stored = vectorstore.get(
        where=where,
        include=["documents", "metadatas"]
    )

    documents = [
        Document(
            page_content=content,
            metadata=metadata or {}
        )
        for content, metadata in zip(
            stored["documents"] or [],
            stored["metadatas"] or []
        )
        if content
    ]

    if not documents:
        raise ValueError("No documents available for BM25 retrieval")

    return BM25Retriever.from_documents(
        documents,
        k=k
    )