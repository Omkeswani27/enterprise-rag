"""LLM answer generation with citations and confidence."""
import openai
from typing import List, Dict, Any
from backend.config import settings

class AnswerGenerator:
    def __init__(self):
        self.client = openai.OpenAI(api_key=settings.openai_api_key)

    def generate(self, query: str, retrieved_docs: List[Dict[str, Any]], username: str) -> Dict[str, Any]:
        if not retrieved_docs:
            return {
                "answer": "I cannot answer that based on available information.",
                "confidence_score": 0.0,
                "citations": [],
                "context_used": False
            }

        # Build numbered context
        context_parts = []
        for i, item in enumerate(retrieved_docs):
            source = item["doc"].metadata.get("source", "unknown")
            snippet = item["doc"].page_content.strip()
            context_parts.append(f"[{i+1}] (Source: {source}) {snippet}")

        context = "\n\n".join(context_parts)
        system_msg = (
            "You are a helpful enterprise assistant. Answer the user's question using ONLY the provided context below. "
            "If the answer cannot be derived from the context, say: 'I cannot answer that based on available information.' "
            "You must cite sources using the numbers in square brackets (e.g., [1], [2]). "
            "Be concise and factual. Do not add information not present in the context."
        )
        user_msg = f"Context:\n{context}\n\nQuestion: {query}\nAnswer:"

        try:
            response = self.client.chat.completions.create(
                model=settings.llm_model,
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": user_msg}
                ],
                temperature=0.1,
                max_tokens=500
            )
            answer = response.choices[0].message.content
        except Exception as e:
            return {"answer": f"Error generating response: {str(e)}", "confidence_score": 0.0, "citations": []}

        # Build citations array
        citations = []
        for i, item in enumerate(retrieved_docs):
            citations.append({
                "id": i+1,
                "source": item["doc"].metadata.get("source", ""),
                "snippet": item["doc"].page_content[:200],
                "score": round(item["score"], 3)
            })

        # Confidence score = average of top document relevance scores
        avg_score = sum(d["score"] for d in retrieved_docs) / len(retrieved_docs)
        confidence = round(avg_score, 2)

        return {
            "answer": answer,
            "confidence_score": confidence,
            "citations": citations,
            "context_used": confidence > 0.3
        }