from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDMixin


class Company(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    business_type: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    industry: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    default_language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    time_zone: Mapped[str] = mapped_column(String(100), default="UTC", nullable=False)

    users: Mapped[List["User"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    customers: Mapped[List["Customer"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    emails: Mapped[List["Email"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    gmail_account: Mapped[Optional["GmailAccount"]] = relationship(back_populates="company", uselist=False, cascade="all, delete-orphan")
    knowledge_base_items: Mapped[List["KnowledgeBaseItem"]] = relationship(back_populates="company", cascade="all, delete-orphan")
    ai_settings: Mapped[Optional["AISettings"]] = relationship(back_populates="company", uselist=False, cascade="all, delete-orphan")
    logs: Mapped[List["Log"]] = relationship(back_populates="company", cascade="all, delete-orphan")


class User(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "users"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    role: Mapped[str] = mapped_column(String(50), default="employee", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="active", nullable=False)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)

    company: Mapped[Company] = relationship(back_populates="users")
    gmail_accounts: Mapped[List["GmailAccount"]] = relationship(back_populates="user")


class GmailAccount(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "gmail_accounts"

    gmail_address: Mapped[str] = mapped_column(String(255), nullable=False)
    oauth_access_token: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    oauth_refresh_token: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sync_status: Mapped[str] = mapped_column(String(50), default="inactive", nullable=False)
    last_sync_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    company: Mapped[Company] = relationship(back_populates="gmail_account")
    user: Mapped[Optional[User]] = relationship(back_populates="gmail_accounts")


class Customer(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "customers"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    company_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    preferred_language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)

    company: Mapped[Company] = relationship(back_populates="customers")
    emails: Mapped[List["Email"]] = relationship(back_populates="customer", cascade="all, delete-orphan")


class Email(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "emails"
    __table_args__ = (
        UniqueConstraint(
            "company_id",
            "gmail_message_id",
            name="uq_emails_company_gmail_message_id",
        ),
        # Purpose-built for the GET /emails list query:
        # WHERE company_id = ? ORDER BY sent_at DESC NULLS LAST.
        Index(
            "ix_emails_company_sent_at",
            "company_id",
            text("sent_at DESC NULLS LAST"),
        ),
    )

    subject: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    body: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    snippet: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sender: Mapped[str] = mapped_column(String(255), nullable=False)
    receiver: Mapped[str] = mapped_column(String(255), nullable=False)
    direction: Mapped[str] = mapped_column(String(20), default="inbound", index=True, nullable=False)
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    category: Mapped[str] = mapped_column(String(100), default="unknown", nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="new", nullable=False)
    confidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ai_reply: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    thread_id: Mapped[Optional[str]] = mapped_column(String(255), index=True, nullable=True)
    gmail_message_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)
    customer_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=True)

    company: Mapped[Company] = relationship(back_populates="emails")
    customer: Mapped[Optional[Customer]] = relationship(back_populates="emails")
    attachments: Mapped[List["Attachment"]] = relationship(back_populates="email", cascade="all, delete-orphan")
    ai_conversations: Mapped[List["AIConversation"]] = relationship(back_populates="email", cascade="all, delete-orphan")


class Attachment(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "attachments"

    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    file_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    storage_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    email_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("emails.id"), nullable=False)

    email: Mapped[Email] = relationship(back_populates="attachments")


class KnowledgeBaseItem(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "knowledge_base_items"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source_type: Mapped[str] = mapped_column(String(100), default="manual", nullable=False)
    source_reference: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)

    company: Mapped[Company] = relationship(back_populates="knowledge_base_items")


class AIConversation(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "ai_conversations"

    prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ai_model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tokens_used: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    processing_time_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    email_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("emails.id"), nullable=False)

    email: Mapped[Email] = relationship(back_populates="ai_conversations")


class AISettings(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "ai_settings"

    auto_reply_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    confidence_threshold: Mapped[float] = mapped_column(Float, default=0.8, nullable=False)
    default_language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    ai_provider: Mapped[str] = mapped_column(String(50), default="openai", nullable=False)
    response_tone: Mapped[str] = mapped_column(String(100), default="professional", nullable=False)
    human_review_rules: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)

    company: Mapped[Company] = relationship(back_populates="ai_settings")


class Log(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "logs"

    event_type: Mapped[str] = mapped_column(String(100), nullable=False)
    message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    company_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False)

    company: Mapped[Company] = relationship(back_populates="logs")