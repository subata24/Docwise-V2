from langchain_core.documents import Document

from backend.retrieval.dense import get_dense_retriever
from backend.retrieval.sparse import get_sparse_retriever
from langchain_core.retrievers import BaseRetriever
from pydantic import ConfigDict


def reciprocal_rank_fusion(
    rankings: list[list[Document]],
    k: int = 60,
    top_n: int = 5
) -> list[Document]:

    scores = {}
    documents = {}

    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):

            key = (
                doc.metadata.get("doc_id"),
                doc.page_content
            )

            scores[key] = scores.get(key, 0) + 1 / (k + rank)
            documents[key] = doc

    ranked_keys = sorted(
        scores,
        key=lambda key: scores[key],
        reverse=True
    )

    return [
        documents[key]
        for key in ranked_keys[:top_n]
    ]



def hybrid_search(
    user_id: str,
    query: str,
    doc_ids: list[str] | None = None,
    k: int = 5
) -> list[Document]:

    dense_retriever = get_dense_retriever(
        user_id,
        doc_ids=doc_ids,
        k=8
    )

    dense_results = dense_retriever.invoke(query)

    try:
        sparse_retriever = get_sparse_retriever(
            user_id,
            doc_ids=doc_ids,
            k=8
        )
        sparse_results = sparse_retriever.invoke(query)

    except ValueError as e:
        if str(e) != "No documents available for BM25 retrieval":
            raise
        sparse_results = []

    if not dense_results and not sparse_results:
        return []

    return reciprocal_rank_fusion(
        [dense_results, sparse_results],
        top_n=k
    )


class HybridRetriever(BaseRetriever):

    user_id: str
    doc_ids: list[str] | None = None
    k: int = 5

    model_config = ConfigDict(arbitrary_types_allowed=True)

    def _get_relevant_documents(self, query: str) -> list[Document]:
        return hybrid_search(
            user_id=self.user_id,
            query=query,
            doc_ids=self.doc_ids,
            k=self.k
        )
