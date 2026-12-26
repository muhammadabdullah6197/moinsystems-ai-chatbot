import pandas as pd
from openai import OpenAI
from app.config import (
    GEMINI_API_KEY, GEMINI_BASE_URL, EMBEDDING_MODEL,
    DATASET_EXCEL_PATH, DATASET_JSONL_PATH
)
from app.database import init_db, SessionLocal
from app.models import KnowledgeDocument, KnowledgeChunk

def run_ingestion():
    init_db()
    client = OpenAI(base_url=GEMINI_BASE_URL, api_key=GEMINI_API_KEY)

    df = pd.read_excel(DATASET_EXCEL_PATH, sheet_name="RAG_Knowledge")
    df.to_json(DATASET_JSONL_PATH, orient="records", lines=True, force_ascii=False)
    print(f"Exported {len(df)} records to {DATASET_JSONL_PATH}")

    texts = df["Embedding Text"].fillna("").astype(str).tolist()
    response = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)

    db = SessionLocal()
    try:
        doc = KnowledgeDocument(id="moinsystems_rag_v2", source_name=DATASET_EXCEL_PATH, version="v2")
        db.merge(doc)
        db.flush()
        for i, row in df.iterrows():
            chunk = KnowledgeChunk(
                id=str(row["ID"]),
                document_id=doc.id,
                title=str(row["Title"]),
                category=str(row["Category"]),
                tags=str(row["Tags"]),
                intents=str(row["Intents"]),
                content=str(row["Content"]),
                embedding=response.data[i].embedding,
            )
            db.merge(chunk)
            
        db.commit()
        print(f"Successfully upserted {len(df)} chunks into PostgreSQL pgvector!")
    finally:
        db.close()

if __name__ == "__main__":
    run_ingestion()