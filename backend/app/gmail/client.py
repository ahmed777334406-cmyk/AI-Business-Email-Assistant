from googleapiclient.discovery import build


def create_gmail_service(credentials):
    """Build an authenticated Gmail API service from OAuth credentials."""
    return build("gmail", "v1", credentials=credentials)


def get_profile(service) -> dict:
    """Return the connected mailbox's profile (emailAddress, totals, historyId)."""
    return service.users().getProfile(userId="me").execute()


def get_profile_address(service) -> str | None:
    """Return the authoritative email address of the connected mailbox.

    Use this when persisting GmailAccount.gmail_address so direction detection
    (inbound vs outbound) compares against the real mailbox, not the login email.
    """
    return get_profile(service).get("emailAddress")


def get_message(service, message_id: str) -> dict:
    return (
        service.users()
        .messages()
        .get(userId="me", id=message_id, format="full")
        .execute()
    )


def list_messages(service, query: str | None = None) -> list[dict]:
    response = service.users().messages().list(userId="me", q=query).execute()
    return response.get("messages", [])


def create_draft(service, message_body: dict) -> dict:
    return (
        service.users()
        .drafts()
        .create(userId="me", body={"message": message_body})
        .execute()
    )


def send_message(service, message_body: dict) -> dict:
    return service.users().messages().send(userId="me", body=message_body).execute()