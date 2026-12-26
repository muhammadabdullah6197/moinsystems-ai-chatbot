import json
import numpy as np
from openai import OpenAI
from app.config import GEMINI_API_KEY, GEMINI_BASE_URL, EMBEDDING_MODEL, RAG_INDEX_PATH

client = OpenAI(base_url=GEMINI_BASE_URL, api_key=GEMINI_API_KEY)

def load_index() -> list[dict]:
    with open(RAG_INDEX_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    a = np.array(vec_a, dtype=np.float32)
    b = np.array(vec_b, dtype=np.float32)
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)

def retrieve_top_k(query: str, index: list[dict], top_k: int = 5, threshold: float = 0.30) -> list[tuple[float, dict]]:
    query_embedding = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=query,
    ).data[0].embedding

    scored = []
    for item in index:
        score = cosine_similarity(query_embedding, item["embedding"])
        if score >= threshold:
            scored.append((score, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[:top_k]
