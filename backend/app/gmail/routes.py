import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from jose import JWTError
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.auth.jwt import create_oauth_state, decode_oauth_state
from app.database.session import get_db
from app.gmail.client import create_gmail_service
from app.gmail.oauth import fetch_token, get_authorization_url
from app.gmail.service import build_credentials, connect_gmail, get_gmail_account, is_gmail_connected, sync_inbox
from app.models import User

router = APIRouter(prefix="/gmail", tags=["Gmail"])


@router.get("/connect")
def connect_gmail_route(current_user=Depends(get_current_user)):
    state = create_oauth_state(str(current_user.id))
    return {"authorization_url": get_authorization_url(state)}


@router.get("/callback")
def gmail_callback(request: Request, db: Session = Depends(get_db)):
    error = request.query_params.get("error")
    if error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Google authorization failed: {error}")

    code = request.query_params.get("code")
    state = request.query_params.get("state")
    if not code or not state:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Missing authorization code or state")

    try:
        payload = decode_oauth_state(state)
        user_id = uuid.UUID(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired OAuth state")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found for callback state")

    try:
        token_data = fetch_token(code)
        account = connect_gmail(db, user, token_data)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Failed to complete Gmail authorization") from exc

    return {"connected": True, "gmail_address": account.gmail_address}


@router.get("/status")
def gmail_status(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return {"connected": is_gmail_connected(db, current_user)}


@router.post("/disconnect")
def disconnect_gmail(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    account = get_gmail_account(db, current_user)
    if not account:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Gmail account not connected")

    account.oauth_access_token = None
    account.oauth_refresh_token = None
    account.sync_status = "disconnected"
    db.add(account)
    db.commit()
    return {"connected": False}


@router.post("/sync")
def sync_gmail(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    account = get_gmail_account(db, current_user)
    if not account or not account.oauth_refresh_token:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Gmail account not connected")

    try:
        credentials = build_credentials(db, account)
        service = create_gmail_service(credentials)
        saved = sync_inbox(db, current_user, service)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Gmail sync failed") from exc

    return {"synced": saved}
