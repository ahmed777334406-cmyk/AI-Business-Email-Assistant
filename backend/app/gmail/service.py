from __future__ import annotations

import base64
import logging
from datetime import datetime, timezone
from email.utils import parseaddr, parsedate_to_datetime
from typing import Any, Iterator

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.settings import settings
from app.gmail.client import create_gmail_service
from app.gmail.oauth import SCOPES
from app.models import Email, GmailAccount

logger = logging.getLogger(__name__)

# Upper bound for a single sync run. The loop paginates through Gmail until it
# hits this many processed messages (or runs out). Raise it for a fuller
# historical backfill, or pass `max_messages` per call.
DEFAULT_MAX_MESSAGES = 500

# Gmail's list endpoint caps page size at 500; 100 keeps each round-trip light.
_PAGE_SIZE = 100

# Status applied to freshly ingested mail (see Phase 4 workflow vocabulary:
# new / synced / needs_review / drafted / sent / archived / failed).
_SYNCED_STATUS = "synced"


# ---------------------------------------------------------------------------
# Credentials / account helpers
# ---------------------------------------------------------------------------
def build_credentials(db, account: GmailAccount) -> Credentials:
    credentials = Credentials(
        token=account.oauth_access_token,
        refresh_token=account.oauth_refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.gmail_client_id,
        client_secret=settings.gmail_client_secret,
        scopes=SCOPES,
    )
    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        account.oauth_access_token = credentials.token
        # Google usually omits the refresh token on refresh; only overwrite if a
        # new one actually came back, otherwise we'd null out a valid token.
        if credentials.refresh_token:
            account.oauth_refresh_token = credentials.refresh_token
        db.add(account)
        db.commit()
        db.refresh(account)
    return credentials


def connect_gmail(db, user, token_data: dict):
    gmail_address = token_data.get("email") or user.email

    account = (
        db.query(GmailAccount)
        .filter(
            GmailAccount.company_id == user.company_id,
            GmailAccount.user_id == user.id,
        )
        .first()
    )
    if not account:
        account = (
            db.query(GmailAccount)
            .filter(GmailAccount.company_id == user.company_id)
            .first()
        )

    if not account:
        account = GmailAccount(
            company_id=user.company_id,
            user_id=user.id,
            gmail_address=gmail_address,
        )
    else:
        account.gmail_address = gmail_address
        account.company_id = user.company_id
        account.user_id = user.id

    account.oauth_access_token = token_data.get("token")
    account.oauth_refresh_token = token_data.get("refresh_token")
    account.sync_status = "connected"

    # TODO: encrypt tokens before storing in the database.
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def get_gmail_account(db, user) -> GmailAccount | None:
    account = (
        db.query(GmailAccount)
        .filter(
            GmailAccount.company_id == user.company_id,
            GmailAccount.user_id == user.id,
        )
        .first()
    )
    if account:
        return account
    return (
        db.query(GmailAccount)
        .filter(GmailAccount.company_id == user.company_id)
        .first()
    )


def is_gmail_connected(db, user) -> bool:
    account = get_gmail_account(db, user)
    return bool(account and account.oauth_refresh_token)


# ---------------------------------------------------------------------------
# Message parsing (shared by fetch_inbox / fetch_email / sync_inbox)
# ---------------------------------------------------------------------------
def _decode(data: str) -> str:
    return base64.urlsafe_b64decode(data.encode()).decode("utf-8", errors="ignore")


def _walk_parts(payload: dict[str, Any]) -> Iterator[tuple[str, str]]:
    """Yield (mime_type, decoded_text) for every leaf part that carries data."""
    parts = payload.get("parts")
    if parts:
        for part in parts:
            yield from _walk_parts(part)
        return
    data = payload.get("body", {}).get("data")
    if data:
        yield payload.get("mimeType", ""), _decode(data)


def _extract_body(payload: dict[str, Any]) -> str | None:
    """Prefer text/plain; fall back to text/html. Handles multipart + nesting.

    The previous implementation only read the top-level body, so multipart
    messages (i.e. most real email) stored an empty body.
    """
    plain: str | None = None
    html: str | None = None
    for mime, text in _walk_parts(payload):
        if mime == "text/plain" and plain is None:
            plain = text
        elif mime == "text/html" and html is None:
            html = text
    return plain if plain is not None else html


def _email_address(header_value: str | None) -> str | None:
    if not header_value:
        return None
    return parseaddr(header_value)[1].lower() or None


def _parse_sent_at(date_header: str | None, internal_date: str | None) -> datetime | None:
    """Resolve a timezone-aware send time.

    Prefer the RFC 2822 `Date` header; fall back to Gmail's `internalDate`
    (epoch milliseconds), which is always present.
    """
    if date_header:
        try:
            dt = parsedate_to_datetime(date_header)
            if dt is not None:
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt
        except (TypeError, ValueError):
            pass
    if internal_date:
        try:
            return datetime.fromtimestamp(int(internal_date) / 1000, tz=timezone.utc)
        except (TypeError, ValueError):
            pass
    return None


def _parse_message(msg: dict[str, Any]) -> dict[str, Any]:
    payload = msg.get("payload", {})
    headers = {h["name"]: h["value"] for h in payload.get("headers", [])}
    return {
        "id": msg["id"],
        "thread_id": msg.get("threadId"),
        "sender": headers.get("From"),
        "receiver": headers.get("To"),
        "subject": headers.get("Subject"),
        "snippet": msg.get("snippet"),
        "date": headers.get("Date"),
        "sent_at": _parse_sent_at(headers.get("Date"), msg.get("internalDate")),
        "body": _extract_body(payload),
        "attachments": [],
    }


def _direction(from_header: str | None, account_address: str | None) -> str:
    from_addr = _email_address(from_header)
    if account_address and from_addr and from_addr == account_address.lower():
        return "outbound"
    return "inbound"


# ---------------------------------------------------------------------------
# Public fetch helpers (unchanged signatures; now share the parser above)
# ---------------------------------------------------------------------------
def fetch_inbox(service, query: str | None = None) -> list[dict[str, Any]]:
    messages = (
        service.users().messages().list(userId="me", q=query).execute().get("messages", [])
    )
    result = []
    for message in messages:
        msg = service.users().messages().get(userId="me", id=message["id"], format="full").execute()
        result.append(_parse_message(msg))
    return result


def fetch_email(service, message_id: str) -> dict[str, Any]:
    msg = service.users().messages().get(userId="me", id=message_id, format="full").execute()
    return _parse_message(msg)


# ---------------------------------------------------------------------------
# Sync
# ---------------------------------------------------------------------------
def sync_inbox(
    db,
    user,
    service,
    *,
    max_messages: int = DEFAULT_MAX_MESSAGES,
    query: str | None = None,
) -> int:
    """Sync INBOX messages into the Email table for the user's company.

    Deduplicates per company on gmail_message_id, parses sender/receiver/subject/
    body/snippet/thread/date, sets direction, and stamps the account's last sync.
    Returns the number of newly saved emails.
    """
    account = get_gmail_account(db, user)
    if not account:
        return 0

    account_address = (account.gmail_address or "").lower()
    saved = 0
    skipped = 0
    processed = 0
    page_token: str | None = None

    try:
        while processed < max_messages:
            page_size = min(_PAGE_SIZE, max_messages - processed)
            response = (
                service.users()
                .messages()
                .list(
                    userId="me",
                    labelIds=["INBOX"],
                    q=query,
                    maxResults=page_size,
                    pageToken=page_token,
                )
                .execute()
            )
            messages = response.get("messages", []) or []
            if not messages:
                break

            for message in messages:
                processed += 1
                message_id = message["id"]

                # Company-scoped dedup: Gmail IDs are unique only within a single
                # mailbox, so we must qualify by company_id.
                already_stored = db.scalar(
                    select(Email.id).where(
                        Email.company_id == user.company_id,
                        Email.gmail_message_id == message_id,
                    )
                )
                if already_stored:
                    skipped += 1
                    continue

                try:
                    msg = (
                        service.users()
                        .messages()
                        .get(userId="me", id=message_id, format="full")
                        .execute()
                    )
                    parsed = _parse_message(msg)
                    email = Email(
                        gmail_message_id=message_id,
                        thread_id=parsed["thread_id"],
                        subject=parsed["subject"],
                        body=parsed["body"],
                        snippet=parsed["snippet"],
                        sender=parsed["sender"] or "",
                        receiver=parsed["receiver"] or "",
                        sent_at=parsed["sent_at"],
                        direction=_direction(parsed["sender"], account_address),
                        status=_SYNCED_STATUS,
                        company_id=user.company_id,
                        # language and category are left at their model defaults
                        # ("en" / "unknown") for the AI phase to populate later.
                    )
                    # Savepoint per message: a constraint conflict (e.g. a race on
                    # the composite unique) rolls back only this row, not the page.
                    with db.begin_nested():
                        db.add(email)
                        db.flush()
                    saved += 1
                except IntegrityError:
                    skipped += 1
                    logger.warning("Skipping duplicate/conflicting message %s", message_id)
                except Exception:  # noqa: BLE001 - one bad message must not kill the run
                    skipped += 1
                    logger.exception("Failed to sync message %s", message_id)

            # Persist progress per page so a later failure can't lose earlier pages.
            db.commit()

            page_token = response.get("nextPageToken")
            if not page_token:
                break

        account.last_sync_at = datetime.now(timezone.utc)
        account.sync_status = "connected"
        db.add(account)
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Gmail sync failed for company %s", user.company_id)
        raise

    logger.info(
        "Gmail sync complete for company %s: saved=%s skipped=%s processed=%s",
        user.company_id,
        saved,
        skipped,
        processed,
    )
    return saved