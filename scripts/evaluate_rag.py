import pandas as pd
from openai import OpenAI
from app.config import GEMINI_API_KEY, GEMINI_BASE_URL, EMBEDDING_MODEL, DATASET_EXCEL_PATH
from app.database import SessionLocal
from app.models import KnowledgeChunk

def main():
    client = OpenAI(base_url=GEMINI_BASE_URL, api_key=GEMINI_API_KEY)
    eval_df = pd.read_excel(DATASET_EXCEL_PATH, sheet_name="RAG_Evaluation")

    db = SessionLocal()
    top3_hits = 0
    top5_hits = 0
    total = len(eval_df)

    for _, row in eval_df.iterrows():
        query = str(row["Query"])
        expected = str(row["Expected Record"]).strip()

        q_vec = client.embeddings.create(model=EMBEDDING_MODEL, input=query).data[0].embedding
        results = (
            db.query(KnowledgeChunk.id)
            .order_by(KnowledgeChunk.embedding.cosine_distance(q_vec))
            .limit(5)
            .all()
        )
        ids = [r[0] for r in results]

        hit3 = expected in ids[:3]
        hit5 = expected in ids[:5]
        if hit3:
            top3_hits += 1
        if hit5:
            top5_hits += 1

        status = "PASS" if hit5 else f"MISS (got {ids})"
        print(f"[{row['ID']}] {status} | Expected: {expected} | Q: {query}")

    db.close()
    print(f"\n=== EVALUATION SUMMARY ===")
    print(f"Top-3 Accuracy: {top3_hits}/{total} ({(top3_hits/total)*100:.1f}%)")
    print(f"Top-5 Accuracy: {top5_hits}/{total} ({(top5_hits/total)*100:.1f}%)")

if __name__ == "__main__":
    main()