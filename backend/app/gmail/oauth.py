import logging

from google_auth_oauthlib.flow import Flow

from app.core.settings import settings
from app.gmail.client import create_gmail_service, get_profile_address

logger = logging.getLogger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/gmail.send",
]


# =========================
# FIXED OAUTH FLOW (IMPORTANT)
# =========================
def get_oauth_flow(state: str | None = None) -> Flow:
    flow = Flow.from_client_config(
        client_config={
            "web": {
                "client_id": settings.gmail_client_id,
                "client_secret": settings.gmail_client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [settings.gmail_redirect_uri],
            }
        },
        scopes=SCOPES,
        state=state,
    )

    flow.redirect_uri = settings.gmail_redirect_uri
    return flow


# =========================
# AUTH URL
# =========================
def get_authorization_url(state: str) -> str:
    flow = get_oauth_flow(state=state)
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )
    return auth_url


# =========================
# TOKEN EXCHANGE
# =========================
def fetch_token(code: str) -> dict:
    flow = get_oauth_flow()
    flow.fetch_token(code=code)
    credentials = flow.credentials

    email = None
    try:
        service = create_gmail_service(credentials)
        email = get_profile_address(service)
    except Exception:
        logger.warning(
            "Could not resolve Gmail profile address during token exchange",
            exc_info=True,
        )

    return {
        "email": email,
        "token": credentials.token,
        "refresh_token": credentials.refresh_token,
        "token_uri": credentials.token_uri,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "scopes": credentials.scopes,
    }