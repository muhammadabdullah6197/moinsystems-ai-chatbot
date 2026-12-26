import uuid
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from openai import OpenAI

from app.config import (
    GEMINI_API_KEY, GEMINI_BASE_URL, CHAT_MODEL, EMBEDDING_MODEL,
    ADMIN_API_KEY, ALLOWED_ORIGINS, LEAD_EMAIL_TO
)
from app.database import init_db, get_db
from app.models import ChatSession, ChatMessage, LeadSubmission, EmailNotification, KnowledgeChunk
from app.schemas import ChatRequest, LeadCaptureRequest
from app.email_service import send_lead_email

app = FastAPI(title="MoinSystems AI Public Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

llm_client = OpenAI(base_url=GEMINI_BASE_URL, api_key=GEMINI_API_KEY)

@app.on_event("startup")
def on_startup():
    init_db()

def detect_buying_intent(text: str) -> bool:
    keywords = ("price", "pricing", "cost", "quote", "budget", "hire", "build", "how much", "estimate")
    lowered = text.lower()
    return any(k in lowered for k in keywords)

@app.get("/api/v1/health")
def health(db: Session = Depends(get_db)):
    chunk_count = db.query(KnowledgeChunk).count()
    return {"status": "ok", "database": "connected", "records_loaded": chunk_count}

@app.post("/api/v1/sessions")
def create_session(db: Session = Depends(get_db)):
    session_id = str(uuid.uuid4())
    db.add(ChatSession(id=session_id))
    db.commit()
    return {"session_id": session_id}

@app.post("/api/v1/chat/messages")
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    sid = req.session_id or str(uuid.uuid4())
    session = db.query(ChatSession).filter(ChatSession.id == sid).first()
    if not session:
        session = ChatSession(id=sid)
        db.add(session)
        db.commit()

    # 1. Embed query and retrieve Top-5 from PostgreSQL pgvector
    q_vec = llm_client.embeddings.create(model=EMBEDDING_MODEL, input=req.message).data[0].embedding
    matches = (
        db.query(KnowledgeChunk)
        .order_by(KnowledgeChunk.embedding.cosine_distance(q_vec))
        .limit(5)
        .all()
    )

    context_text = (
        "\n\n".join(f"[{m.id}] {m.title}: {m.content}" for m in matches)
        if matches
        else "No relevant company records found."
    )

    # 2. Detect intent and build grounded prompt
    is_buying = detect_buying_intent(req.message)
    intent = "pricing_lead" if is_buying else "general_query"

    system_prompt = (
        "You are the official AI assistant for MoinSystems AI.\n"
        "RULES:\n"
        "- Answer ONLY using the COMPANY KNOWLEDGE below.\n"
        "- Never invent prices, clients, case studies, guarantees, or timelines.\n"
        "- If the answer is not in the knowledge below, politely say you cannot confirm and offer human contact.\n"
        "- If asked about pricing, explain that pricing depends on scope and requirements, then invite them to share their name, email, and contact number.\n\n"
        f"COMPANY KNOWLEDGE:\n{context_text}"
    )

    recent_msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == sid)
        .order_by(ChatMessage.created_at.desc())
        .limit(4)
        .all()
    )
    messages = [{"role": "system", "content": system_prompt}]
    for msg in reversed(recent_msgs):
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": req.message})

    completion = llm_client.chat.completions.create(model=CHAT_MODEL, messages=messages)
    answer = completion.choices[0].message.content

    # 3. Persist conversation in PostgreSQL
    db.add(ChatMessage(session_id=sid, role="user", content=req.message, intent=intent))
    db.add(ChatMessage(session_id=sid, role="assistant", content=answer, intent=intent))
    db.commit()

    return {
        "session_id": sid,
        "answer": answer,
        "retrieved_ids": [m.id for m in matches],
        "lead_capture_required": is_buying,
    }

@app.post("/api/v1/lead-capture")
def capture_lead(req: LeadCaptureRequest, db: Session = Depends(get_db)):
    if len(req.full_name.strip()) < 2:
        raise HTTPException(status_code=400, detail="Please enter a valid full name.")
    if len(req.contact_number.strip()) < 7:
        raise HTTPException(status_code=400, detail="Please enter a valid contact number.")

    session = db.query(ChatSession).filter(ChatSession.id == req.session_id).first()
    if not session:
        session = ChatSession(id=req.session_id)
        db.add(session)
        db.flush()

    lead = LeadSubmission(
        session_id=req.session_id,
        full_name=req.full_name,
        email=req.email,
        contact_number=req.contact_number,
        project_summary=req.project_summary,
    )
    db.add(lead)
    db.flush()

    sent = send_lead_email(req.model_dump())
    db.add(EmailNotification(
        lead_id=lead.id,
        recipient=LEAD_EMAIL_TO or "test@example.com",
        subject="New Website Chatbot Lead — MoinSystems AI",
        status="sent" if sent else "failed",
        error_message=None if sent else "SMTP delivery failed",
    ))
    db.commit()

    if not sent:
        return {"success": False, "message": "Could not send your request right now. Please try again later."}

    return {"success": True, "message": "Thank you! Your details have been submitted."}

@app.post("/api/v1/admin/reindex")
def admin_reindex(x_admin_key: str = Header(default="")):
    if x_admin_key != ADMIN_API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")
    from scripts.ingest import run_ingestion
    run_ingestion()
    return {"status": "ok", "message": "RAG index refreshed"}