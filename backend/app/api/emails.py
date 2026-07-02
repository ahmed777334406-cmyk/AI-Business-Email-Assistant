import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, nullslast, select
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.database.session import get_db
from app.models import Email
from app.schemas.emails import EmailList, EmailListItem, EmailRead

router = APIRouter(prefix="/emails", tags=["Emails"])


@router.get("", response_model=EmailList)
def list_emails(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
    page: int = Query(1, ge=1, description="1-based page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page (max 100)"),
    status_filter: str | None = Query(None, alias="status"),
    language: str | None = Query(None),
    category: str | None = Query(None),
    sender: str | None = Query(None, description="Case-insensitive partial match"),
):
    # Company scoping is always applied first and is not overridable by query.
    filters = [Email.company_id == current_user.company_id]
    if status_filter is not None:
        filters.append(Email.status == status_filter)
    if language is not None:
        filters.append(Email.language == language)
    if category is not None:
        filters.append(Email.category == category)
    if sender is not None:
        filters.append(Email.sender.ilike(f"%{sender}%"))

    total = db.scalar(select(func.count(Email.id)).where(*filters)) or 0

    stmt = (
        select(Email)
        .where(*filters)
        # Newest first; emails without a parsed date sink to the bottom.
        # created_at / id are deterministic tiebreakers so paging is stable.
        .order_by(
            nullslast(Email.sent_at.desc()),
            Email.created_at.desc(),
            Email.id.desc(),
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    emails = db.scalars(stmt).all()

    total_pages = (total + page_size - 1) // page_size if total else 0
    return EmailList(
        items=[EmailListItem.model_validate(email) for email in emails],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{email_id}", response_model=EmailRead)
def get_email(
    email_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    email = db.scalar(
        select(Email).where(
            Email.id == email_id,
            Email.company_id == current_user.company_id,
        )
    )
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email not found",
        )
    return email