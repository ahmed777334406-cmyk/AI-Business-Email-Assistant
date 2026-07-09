import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, status
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.deps import get_current_user
from app.auth.jwt import create_access_token, create_oauth_state, decode_oauth_state
from app.auth.schemas import TokenResponse, UserLogin, UserRegister, UserResponse
from app.auth.service import authenticate_user, register_user
from app.database.session import get_db
from app.gmail.client import create_gmail_service
from app.gmail.oauth import fetch_token, get_authorization_url
from app.gmail.service import (
    build_credentials,
    connect_gmail,
    get_gmail_account,
    is_gmail_connected,
    sync_inbox,
)
from app.models import User

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Auth"])


@router.post("/auth/register", response_model=TokenResponse)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    try:
        user = register_user(db, name=payload.name, email=str(payload.email), password=payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    token = create_access_token(str(user.id))
    return {"access_token": token, "token_type": "bearer"}


@router.post("/auth/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = authenticate_user(db, email=str(payload.email), password=payload.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    token = create_access_token(str(user.id))
    return {"access_token": token, "token_type": "bearer"}


@router.get("/auth/me", response_model=UserResponse)
def get_me(current_user=Depends(get_current_user)):
    return UserResponse(
        id=str(current_user.id),
        name=current_user.name,
        email=current_user.email,
        role=current_user.role,
        status=current_user.status,
    )


gmail_router = APIRouter(prefix="/gmail", tags=["Gmail"])


@gmail_router.get("/connect")
def connect_gmail_route(current_user=Depends(get_current_user)):
    state = create_oauth_state(str(current_user.id))
    return {"authorization_url": get_authorization_url(state)}


@gmail_router.get("/callback")
def gmail_callback(request: Request, db: Session = Depends(get_db)):
    error = request.query_params.get("error")
    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Google authorization failed: {error}",
        )

    code = request.query_params.get("code")
    state = request.query_params.get("state")
    if not code or not state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing authorization code or state",
        )

    try:
        payload = decode_oauth_state(state)
        user_id = uuid.UUID(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OAuth state",
        )

    user = db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found for callback state",
        )

    try:
        token_data = fetch_token(code)
        account = connect_gmail(db, user, token_data)
    except Exception:
        logger.exception("Gmail token exchange/connect failed for user %s", user_id)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Failed to complete Gmail authorization",
        )

    return {"connected": True, "gmail_address": account.gmail_address}


@gmail_router.get("/status")
def gmail_status(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    return {"connected": is_gmail_connected(db, current_user)}


@gmail_router.post("/disconnect")
def disconnect_gmail(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    account = get_gmail_account(db, current_user)
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Gmail account not connected",
        )

    account.oauth_access_token = None
    account.oauth_refresh_token = None
    account.sync_status = "disconnected"
    db.add(account)
    db.commit()
    return {"connected": False}


@gmail_router.post("/sync")
def sync_gmail(current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    account = get_gmail_account(db, current_user)
    if not account or not account.oauth_refresh_token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Gmail account not connected",
        )

    try:
        credentials = build_credentials(db, account)
        service = create_gmail_service(credentials)
        saved = sync_inbox(db, current_user, service)
    except Exception:
        logger.exception("Gmail sync failed for user %s", current_user.id)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gmail sync failed",
        )

    return {"synced": saved}


router.include_router(gmail_router)