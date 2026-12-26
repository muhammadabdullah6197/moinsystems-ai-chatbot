from typing import Optional
from pydantic import BaseModel, EmailStr

class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str

class LeadCaptureRequest(BaseModel):
    session_id: str
    full_name: str
    email: EmailStr
    contact_number: str
    project_summary: Optional[str] = None
    