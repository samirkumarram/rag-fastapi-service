import json
import math
from pathlib import Path

import httpx


class RAGService:
    def __init__(
        self,
        vector_store_path: Path,
        embed_url: str,
        chat_url: str,
        embed_model: str,
        chat_model: str,
        top_k: int = 3,
    ):
        self.embed_url = embed_url
        self.chat_url = chat_url
        self.embed_model = embed_model
        self.chat_model = chat_model
        self.top_k = top_k

        # Load existing document embeddings.
        self.vectors = json.loads(
            vector_store_path.read_text(encoding="utf-8")
        )

    def get_embedding(self, text: str) -> list[float]:
        payload = {
            "model": self.embed_model,
            "input": "search_query: " + text,
        }

        response = httpx.post(
            self.embed_url,
            json=payload,
            timeout=30.0,
        )
        response.raise_for_status()

        return response.json()["embeddings"][0]

    @staticmethod
    def cosine_similarity(
        vector_a: list[float],
        vector_b: list[float],
    ) -> float:
        if len(vector_a) != len(vector_b):
            raise ValueError("Embedding dimensions do not match")

        dot_product = sum(
            a * b for a, b in zip(vector_a, vector_b)
        )

        magnitude_a = math.sqrt(sum(a * a for a in vector_a))
        magnitude_b = math.sqrt(sum(b * b for b in vector_b))

        if magnitude_a == 0 or magnitude_b == 0:
            return 0.0

        return dot_product / (magnitude_a * magnitude_b)

    def retrieve(self, question: str) -> list[dict]:
        query_embedding = self.get_embedding(question)

        scored_chunks = []

        for chunk in self.vectors:
            score = self.cosine_similarity(
                query_embedding,
                chunk["embedding"],
            )

            scored_chunks.append({
                "document": chunk["document"],
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "similarity": score,
            })

        scored_chunks.sort(
            key=lambda item: item["similarity"],
            reverse=True,
        )

        return scored_chunks[:self.top_k]

    def generate_answer(
        self,
        question: str,
        retrieved_chunks: list[dict],
    ) -> str:
        context = "\n\n".join(
            chunk["text"] for chunk in retrieved_chunks
        )

        prompt = f"""
Answer the question using only the provided context.
If the answer is not available in the context, say "I don't know".

Question:
{question}

Context:
{context}
"""

        payload = {
            "model": self.chat_model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "think": False,
            "stream": False,
            "options": {
                "num_predict": 512,
            },
        }

        response = httpx.post(
            self.chat_url,
            json=payload,
            timeout=600.0,
        )
        response.raise_for_status()

        return response.json()["message"]["content"]

    def ask(self, question: str) -> dict:
        retrieved_chunks = self.retrieve(question)

        answer = self.generate_answer(
            question,
            retrieved_chunks,
        )

        citations = [
            {
                "source": document,
            }
            for document in dict.fromkeys(
                chunk["document"] for chunk in retrieved_chunks
            )
        ]

        return {
            "answer": answer,
            "citations": citations,
        }
