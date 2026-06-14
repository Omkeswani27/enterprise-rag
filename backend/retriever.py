"""Hybrid retrieval: Vector + BM25 with rank fusion and reranking."""
import os
from typing import List, Dict, Any
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceBgeEmbeddings
from langchain.schema import Document
import chromadb
from backend.config import settings
from backend.rbac import rbac
from backend.router import router

class HybridRetriever:
    def __init__(self):
        # Embeddings
        self.embeddings = HuggingFaceBgeEmbeddings(
            model_name=settings.embedding_model,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )
        # Chroma
        self.vectorstore = Chroma(
            persist_directory=settings.vector_db_path,
            embedding_function=self.embeddings,
            collection_name="enterprise_docs"
        )
        # BM25
        self._build_bm25()
        # Reranker
        if settings.use_reranker:
            self.reranker = CrossEncoder(settings.reranker_model)
        else:
            self.reranker = None

    def _build_bm25(self):
        # Fetch all documents from Chroma
        collection = self.vectorstore._collection
        results = collection.get(include=["documents", "metadatas", "ids"])
        self.all_texts = results["documents"]
        self.all_metadatas = results["metadatas"]
        self.all_ids = results["ids"]
        # Tokenize for BM25
        self.bm25 = BM25Okapi([text.split() for text in self.all_texts])

    def _rbac_filtered_indices(self, username: str) -> List[int]:
        """Return indices of documents the user is allowed to see."""
        allowed = []
        for i, meta in enumerate(self.all_metadatas):
            if rbac.has_access(username, meta):
                allowed.append(i)
        return allowed

    def retrieve(self, query: str, username: str, top_k: int = None) -> List[Dict[str, Any]]:
        if top_k is None:
            top_k = settings.retrieval_top_k

        # Get allowed indices
        allowed_idx = self._rbac_filtered_indices(username)
        if not allowed_idx:
            return []

        # Vector search (already filtered by RBAC later, but we can't pass filter directly;
        # we'll retrieve all then filter for consistency with BM25)
        vector_results = self.vectorstore.similarity_search_with_score(query, k=len(self.all_ids))
        # Build id->score map for vector
        vec_scores = {}
        for doc, score in vector_results:
            # Chroma returns distance (lower is better), convert to similarity
            sim = 1.0 - score  # roughly
            vec_scores[doc.page_content] = sim

        # BM25 search across all documents, but restrict to allowed indices
        tokenized_query = query.split()
        bm25_scores = self.bm25.get_scores(tokenized_query)
        # Restrict scores to allowed indices
        filtered_bm25 = [(i, bm25_scores[i]) for i in allowed_idx]

        # Combine via Reciprocal Rank Fusion (RRF)
        # First rank both lists
        vec_ranked = sorted([(text, sim) for text, sim in vec_scores.items() if any(
            self.all_texts[i] == text for i in allowed_idx)], key=lambda x: x[1], reverse=True)
        bm25_ranked = sorted(filtered_bm25, key=lambda x: x[1], reverse=True)

        # Assign ranks
        def get_rrf_score(vec_ranked, bm25_ranked):
            rrf = {}
            for rank, (text, _) in enumerate(vec_ranked[:100], start=1):
                rrf[text] = rrf.get(text, 0) + 1.0 / (60 + rank)
            for rank, (idx, _) in enumerate(bm25_ranked[:100], start=1):
                text = self.all_texts[idx]
                rrf[text] = rrf.get(text, 0) + 1.0 / (60 + rank)
            return rrf

        rrf_scores = get_rrf_score(vec_ranked, bm25_ranked)
        # Sort by RRF score
        sorted_texts = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)[:top_k*2]  # oversample for reranker

        # Build Document list from texts
        docs = []
        for text, rrf_score in sorted_texts:
            # find matching metadata
            for i, t in enumerate(self.all_texts):
                if t == text:
                    meta = self.all_metadatas[i]
                    doc = Document(page_content=text, metadata=meta)
                    docs.append({"doc": doc, "rrf_score": rrf_score, "id": self.all_ids[i]})
                    break

        # Rerank if configured
        if self.reranker:
            cross_input = [[query, doc["doc"].page_content] for doc in docs]
            cross_scores = self.reranker.predict(cross_input)
            for i, doc in enumerate(docs):
                doc["rerank_score"] = cross_scores[i]
            docs.sort(key=lambda x: x["rerank_score"], reverse=True)
            final_docs = docs[:top_k]
            # Normalize scores to confidence
            max_score = max(d["rerank_score"] for d in final_docs) if final_docs else 0
            for d in final_docs:
                d["score"] = d["rerank_score"] / max_score if max_score else 0
        else:
            final_docs = docs[:top_k]
            max_rrf = max(d["rrf_score"] for d in final_docs) if final_docs else 0
            for d in final_docs:
                d["score"] = d["rrf_score"] / max_rrf if max_rrf else 0

        return final_docs