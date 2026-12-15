from pathlib import Path

from rag_lab.rag import RAGService


rag = RAGService(
    vector_store_path=Path("rag_lab/vector_db/fixed_size.json"),
    embed_url="http://localhost:11434/api/embed",
    chat_url="http://localhost:11434/api/chat",
    embed_model="nomic-embed-text",
    chat_model="qwen3.5:2b",
)

result = rag.ask(
    "How many paid leave days do employees receive annually?"
)

print("Answer:", result["answer"])
print("Citations:", result["citations"])
