from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    tenant_slug: str = "demo"


class UserOut(BaseModel):
    id: UUID
    email: str
    full_name: str | None
    role: str
    tenant_id: UUID

    model_config = {"from_attributes": True}


class DocumentOut(BaseModel):
    id: UUID
    filename: str
    mime_type: str | None
    status: str
    task_id: str | None
    page_count: int
    chunk_count: int
    error_message: str | None
    created_at: str | None = None

    model_config = {"from_attributes": True}


class UploadResponse(BaseModel):
    document_id: UUID
    task_id: str
    status: str


class SourceItem(BaseModel):
    doc_id: str
    chunk_id: str
    doc_title: str = ""
    page: int = 1
    score: float = 0.0
    excerpt: str = ""


class ChatRequest(BaseModel):
    conversation_id: UUID | None = None
    message: str
    knowledge_base_id: UUID
    stream: bool = True


class ChatDoneEvent(BaseModel):
    conversation_id: str
    answer: str
    sources: list[SourceItem] = Field(default_factory=list)
    route: str = "general"
    refused: bool = False
    tokens_used: int = 0


class FeedbackRequest(BaseModel):
    message_id: UUID | None = None
    rating: int = Field(ge=-1, le=1)
    comment: str | None = None
    question: str | None = None
    answer: str | None = None


class AuditLogOut(BaseModel):
    id: UUID
    action: str
    question: str | None
    answer: str | None
    created_at: str | None = None

    model_config = {"from_attributes": True}


class ConversationOut(BaseModel):
    id: UUID
    title: str | None
    created_at: str | None = None

    model_config = {"from_attributes": True}


class StatsOut(BaseModel):
    document_count: int
    conversation_count: int
    feedback_count: int
    bad_case_count: int
