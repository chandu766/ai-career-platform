"""Auth routes: register, login, refresh, me."""
import hashlib
import secrets
import httpx
from datetime import datetime, timezone



from fastapi import APIRouter, Depends, HTTPException, status
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.deps import get_current_user
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.db.base import get_db
from app.models.orm import RefreshToken, Role, User, _to_aware
from app.schemas.payloads import (
    ForgotPasswordIn,
    VerifyResetOTPIn,
    ResetPasswordIn,
    LoginIn,
    RefreshIn,
    RegisterIn,
    TokenOut,
    UserOut,
)

from jose import jwt

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/forgot-password")
async def forgot_password(
    payload: ForgotPasswordIn,
    db: AsyncSession = Depends(get_db),
) -> dict:
    email = payload.email.lower()

    result = await db.execute(
        select(User).where(User.email == email)
    )

    user = result.scalar_one_or_none()

    if user:
        # Generate a secure 6-digit OTP
        otp = f"{secrets.randbelow(1_000_000):06d}"

        # Store the hashed OTP in Redis for 10 minutes
        await _store_reset_otp(email, otp)

        # Send OTP through Brevo
        await _send_reset_otp_email(email, otp)

    # Keep response generic for security
    return {
        "message": "If the email is registered, a password reset OTP has been sent."
    }
    
@router.post("/verify-reset-otp")
async def verify_reset_otp(
    payload: VerifyResetOTPIn,
) -> dict:
    email = payload.email.lower()

    redis = Redis.from_url(
        settings.redis_url,
        decode_responses=True,
    )

    key = f"password_reset:{email}"

    try:
        stored_hash = await redis.get(key)

        if not stored_hash:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "OTP expired or invalid",
            )

        if not secrets.compare_digest(
            stored_hash,
            _otp_hash(payload.otp),
        ):
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "OTP expired or invalid",
            )

        return {
            "message": "OTP verified successfully."
        }
        
    finally:
        await redis.aclose()
        
@router.post("/reset-password")
async def reset_password(
    payload: ResetPasswordIn,
    db: AsyncSession = Depends(get_db),
) -> dict:
    email = payload.email.lower()

    redis = Redis.from_url(
        settings.redis_url,
        decode_responses=True,
    )

    key = f"password_reset:{email}"

    try:
        stored_hash = await redis.get(key)

        if not stored_hash:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "OTP expired or invalid",
            )

        if not secrets.compare_digest(
            stored_hash,
            _otp_hash(payload.otp),
        ):
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "OTP expired or invalid",
            )

        result = await db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                "Unable to reset password",
            )

        user.password_hash = hash_password(payload.new_password)

        await redis.delete(key)

        return {
            "message": "Password reset successfully."
        }

    

    finally:
        await redis.aclose()    

OTP_TTL_SECONDS = 600


def _otp_hash(otp: str) -> str:
    return hashlib.sha256(otp.encode()).hexdigest()


async def _store_reset_otp(email: str, otp: str) -> None:
    redis = Redis.from_url(settings.redis_url, decode_responses=True)

    key = f"password_reset:{email.lower()}"

    try:
        await redis.set(
            key,
            _otp_hash(otp),
            ex=OTP_TTL_SECONDS,
        )
    finally:
        await redis.aclose()
        
        
async def _send_reset_otp_email(email: str, otp: str) -> None:
    if not settings.brevo_api_key or not settings.brevo_sender_email:
        raise HTTPException(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "Email service is not configured",
        )

    payload = {
        "sender": {
            "name": settings.brevo_sender_name,
            "email": settings.brevo_sender_email,
        },
        "to": [
            {
                "email": email,
            }
        ],
        "subject": "Password Reset OTP - AI Career Platform",
        "htmlContent": f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>AI Career Platform</h2>

                <p>You requested a password reset.</p>

                <p>Your password reset OTP is:</p>

                <h1 style="letter-spacing: 6px;">
                    {otp}
                </h1>

                <p>
                    This OTP is valid for <strong>10 minutes</strong>.
                </p>

                <p>
                    If you did not request a password reset,
                    you can safely ignore this email.
                </p>

                <br>

                <p>
                    Regards,<br>
                    AI Career Platform
                </p>
            </body>
        </html>
        """,
    }

    headers = {
        "accept": "application/json",
        "api-key": settings.brevo_api_key,
        "content-type": "application/json",
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(
            "https://api.brevo.com/v3/smtp/email",
            headers=headers,
            json=payload,
        )

        response.raise_for_status()

@router.post("/register", response_model=UserOut, status_code=201)
async def register(payload: RegisterIn, db: AsyncSession = Depends(get_db)) -> User:
    existing = await db.scalar(select(User).where(User.email == payload.email.lower()))
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    user = User(
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        role=Role(payload.role),
    )
    db.add(user)
    await db.flush()
    return user


@router.post("/login", response_model=TokenOut)
async def login(payload: LoginIn, db: AsyncSession = Depends(get_db)) -> TokenOut:
    user = await db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is disabled")

    access = create_access_token(user.id, extra={"role": user.role.value})
    refresh, expires_at = create_refresh_token(user.id)
    db.add(RefreshToken(user_id=user.id, token=refresh, expires_at=expires_at))

    return TokenOut(
        access_token=access,
        refresh_token=refresh,
        expires_in=settings.jwt_access_ttl_min * 60,
    )


@router.post("/refresh", response_model=TokenOut)
async def refresh(payload: RefreshIn, db: AsyncSession = Depends(get_db)) -> TokenOut:
    creds = HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    try:
        data = decode_token(payload.refresh_token)
        if data.get("type") != "refresh":
            raise creds
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Refresh token expired")
    except jwt.JWTError:
        raise creds

    record = await db.scalar(select(RefreshToken).where(RefreshToken.token == payload.refresh_token))
    if record is None or record.revoked or _to_aware(record.expires_at) < datetime.now(timezone.utc):
        raise creds
    user = await db.get(User, int(data["sub"]))
    if user is None or not user.is_active:
        raise creds

    # rotate
    record.revoked = True
    new_refresh, new_exp = create_refresh_token(user.id)
    db.add(RefreshToken(user_id=user.id, token=new_refresh, expires_at=new_exp))
    new_access = create_access_token(user.id, extra={"role": user.role.value})
    return TokenOut(
        access_token=new_access,
        refresh_token=new_refresh,
        expires_in=settings.jwt_access_ttl_min * 60,
    )


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)) -> User:
    return user
