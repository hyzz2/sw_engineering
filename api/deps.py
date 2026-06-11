"""
FastAPI 의존성 주입 모듈.
라우터에서 `Depends(get_current_user)` 형태로 사용한다.

개발 모드(APP_ENV=development)에서는 토큰이 없어도 dummy user를 반환해
프론트엔드 E2E 테스트가 가능하게 한다. production에서는 반드시 토큰 검증.
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from auth.jwt import verify_token
from api.config import settings

# Bearer 토큰 추출기 — 개발 모드에서는 토큰 없어도 None 반환
_bearer = HTTPBearer(auto_error=False)

# 개발 모드 더미 사용자 (인증 우회 시 반환)
_DEV_USER = {
    "sub": "dev-user-00000000",
    "email": "dev@moodia.local",
    "nickname": "개발자",
    "role": "user",
}


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
) -> dict:
    """
    Authorization 헤더에서 JWT Access 토큰을 검증하고 페이로드를 반환한다.

    개발 모드(`APP_ENV=development`):
        - 토큰 없거나 잘못되면 dev 사용자 반환 (E2E 테스트용)
    Production 모드:
        - 토큰 필수, 무효 시 401

    Returns:
        dict: JWT 페이로드 (sub, email, role 등)

    Raises:
        HTTPException 401: production 모드에서 토큰이 없거나 유효하지 않은 경우
    """
    is_dev = settings.app_env == "development"

    # 토큰 없는 경우
    if credentials is None:
        if is_dev:
            return _DEV_USER
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="인증 토큰이 필요합니다.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 토큰 있는 경우 — 정상 검증
    payload = verify_token(credentials.credentials, expected_type="access")
    if payload is None:
        if is_dev:
            return _DEV_USER  # 개발 모드: 무효 토큰도 통과
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="유효하지 않거나 만료된 토큰입니다.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


async def get_current_admin(
    current_user: dict = Depends(get_current_user),
) -> dict:
    """
    현재 사용자가 관리자(role == 'admin')인지 확인한다.

    Raises:
        HTTPException 403: 관리자 권한이 없는 경우
    """
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="관리자 권한이 필요합니다.",
        )
    return current_user
