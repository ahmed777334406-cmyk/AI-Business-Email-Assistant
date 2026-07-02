import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class EmailListItem(BaseModel):
    """Lightweight email shape for paginated lists (no body)."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    thread_id: str | None = None
    sender: str
    receiver: str
    subject: str | None = None
    snippet: str | None = None
    direction: str
    language: str
    category: str
    status: str
    sent_at: datetime | None = None
    created_at: datetime


class EmailRead(EmailListItem):
    """Full email shape for the detail endpoint.

    ai_reply / confidence_score are part of the model but remain null until the
    AI phase populates them.
    """

    body: str | None = None
    ai_reply: str | None = None
    confidence_score: float | None = None
    gmail_message_id: str | None = None
    customer_id: uuid.UUID | None = None
    updated_at: datetime


class EmailList(BaseModel):
    """Paginated envelope for GET /emails."""

    items: list[EmailListItem]
    total: int
    page: int
    page_size: int
    total_pages: int