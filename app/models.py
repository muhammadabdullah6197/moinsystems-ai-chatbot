from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Integer
from pgvector.sqlalchemy import Vector
from app.database import Base

class ChatSession(Base):
    __tablename__ = "chat_session"
    id = Column(String, primary_key=True)
    source_page = Column(String, nullable=True)
    status = Column(String, default="active")
    started_at = Column(DateTime, default=datetime.utcnow)
    last_activity_at = Column(DateTime, default=datetime.utcnow)

class ChatMessage(Base):
    __tablename__ = "chat_message"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("chat_session.id"), nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    intent = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class LeadSubmission(Base):
    __tablename__ = "lead_submission"
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey("chat_session.id"), nullable=False)
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    contact_number = Column(String, nullable=False)
    company_name = Column(String, nullable=True)
    project_summary = Column(Text, nullable=True)
    service_interest = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class EmailNotification(Base):
    __tablename__ = "email_notification"
    id = Column(Integer, primary_key=True, autoincrement=True)
    lead_id = Column(Integer, ForeignKey("lead_submission.id"), nullable=False)
    recipient = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    status = Column(String, nullable=False)  # sent / failed
    error_message = Column(Text, nullable=True)
    sent_at = Column(DateTime, default=datetime.utcnow)

class KnowledgeDocument(Base):
    __tablename__ = "knowledge_document"
    id = Column(String, primary_key=True)
    source_name = Column(String, nullable=False)
    version = Column(String, default="v2")
    created_at = Column(DateTime, default=datetime.utcnow)

class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunk"
    id = Column(String, primary_key=True)  # e.g. company_001
    document_id = Column(String, ForeignKey("knowledge_document.id"), nullable=False)
    title = Column(String, nullable=False)
    category = Column(String, nullable=True)
    tags = Column(String, nullable=True)
    intents = Column(String, nullable=True)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(3072))  # gemini-embedding-001 outputs 3072 dimensions