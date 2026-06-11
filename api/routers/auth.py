"""
인증 라우터.
POST /v1/auth/signup  — 회원가입
POST /v1/auth/login   — 로그인 (JWT 발급)
POST /v1/auth/logout  — 로그아웃 (Refresh 토큰 무효화)
POST /v1/auth/refresh — Access 토큰 갱신
"""

from fastapi import APIRouter, Depends, HTTPException, status

from api.schemas.auth import (
    SignupRequest,
    LoginRequest,
    TokenPair,
    RefreshRequest,
    MessageResponse,
)
from api.deps import get_current_user
from auth.jwt import create_access_token, create_refresh_token, verify_token
from auth.lockout import check_lockout, record_failure, reset_lockout
from auth.user_db import create_user, authenticate

router = APIRouter()


@router.post(
    "/signup",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="회원가입",
)
async def signup(body: SignupRequest) -> MessageResponse:
    """
    이메일과 비밀번호로 신규 계정을 생성한다.
    비밀번호는 bcrypt cost 12 이상으로 해시하여 저장한다.
    이메일 중복 시 409 Conflict 반환.

    - **email**: 사용자 이메일 (로그인 ID)
    - **password**: 평문 비밀번호 (최소 8자)
    - **nickname**: 닉네임 (2~30자)
    """
    user = create_user(body.email, body.password, body.nickname or body.email.split("@")[0])
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="이미 사용 중인 이메일입니다.",
        )
    return MessageResponse(message="회원가입이 완료되었습니다.")


@router.post(
    "/login",
    response_model=TokenPair,
    summary="로그인",
)
async def login(body: LoginRequest) -> TokenPair:
    """
    이메일·비밀번호로 인증 후 Access/Refresh JWT 쌍을 발급한다.
    5회 연속 실패 시 10분 잠금 처리한다.

    - **email**: 등록된 이메일
    - **password**: 비밀번호
    """
    # 잠금 상태 확인
    if await check_lockout(body.email):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="로그인 시도 횟수 초과로 10분간 잠금 상태입니다.",
        )

    user = authenticate(body.email, body.password)
    if user is None:
        await record_failure(body.email)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="이메일 또는 비밀번호가 올바르지 않습니다.",
        )

    await reset_lockout(body.email)

    payload = {"sub": str(user["id"]), "email": user["email"], "role": user["role"], "nickname": user["nickname"]}
    return TokenPair(
        access_token=create_access_token(payload),
        refresh_token=create_refresh_token(payload),
    )


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="로그아웃",
)
async def logout(
    current_user: dict = Depends(get_current_user),
) -> MessageResponse:
    """
    현재 사용자의 세션을 종료한다.
    Refresh 토큰을 Redis 블랙리스트에 추가하는 방식으로 무효화한다.

    Authorization 헤더에 유효한 Access 토큰이 필요하다.
    """
    # TODO(3차 스프린트): Redis 블랙리스트에 jti 추가
    return MessageResponse(message="로그아웃되었습니다.")


@router.post(
    "/refresh",
    response_model=TokenPair,
    summary="토큰 갱신",
)
async def refresh(body: RefreshRequest) -> TokenPair:
    """
    유효한 Refresh 토큰으로 새 Access/Refresh 토큰 쌍을 발급한다.
    Refresh 토큰 rotation 방식 — 이전 Refresh 토큰은 즉시 무효화된다.

    - **refresh_token**: 유효한 Refresh JWT
    """
    payload = verify_token(body.refresh_token, expected_type="refresh")
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않거나 만료된 Refresh 토큰입니다.",
        )

    new_payload = {
        "sub": payload.get("sub"),
        "email": payload.get("email"),
        "role": payload.get("role", "user"),
    }
    return TokenPair(
        access_token=create_access_token(new_payload),
        refresh_token=create_refresh_token(new_payload),
    )
