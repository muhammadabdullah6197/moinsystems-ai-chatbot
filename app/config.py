import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-2.5-flash")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")

DATABASE_URL = os.getenv("DATABASE_URL", "")
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "dev-admin-key")
ALLOWED_ORIGINS = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",")]
RATE_LIMIT_PER_MIN = int(os.getenv("RATE_LIMIT_PER_MIN", "30"))

SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
LEAD_EMAIL_TO = os.getenv("LEAD_EMAIL_TO", "")

DATASET_EXCEL_PATH = "data/MoinSystems_AI_Public_Chatbot_RAG_Dataset_v2 (1).xlsx"
DATASET_JSONL_PATH = "data/dataset.jsonl"
RAG_INDEX_PATH = "data/rag_index.json"