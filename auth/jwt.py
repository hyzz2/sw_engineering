"""
JWT 토큰 발급·검증 모듈.

- Access 토큰: 15분 유효
- Refresh 토큰: 7일 유효
- 알고리즘: HS256 (환경변수 JWT_ALGORITHM으로 변경 가능)
- 비밀키: 반드시 환경변수 JWT_SECRET에서 로드 (하드코딩 금지)
"""

from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt

from api.config import settings


def _now_utc() -> datetime:
    """현재 UTC 시각을 반환한다."""
    return datetime.now(tz=timezone.utc)


def create_access_token(payload: dict) -> str:
    """
    Access JWT를 생성한다 (유효기간 15분).

    Args:
        payload: 토큰에 포함할 사용자 정보 (sub, email, role 등)

    Returns:
        str: 서명된 JWT 문자열
    """
    data = payload.copy()
    data["type"] = "access"
    data["exp"] = _now_utc() + timedelta(minutes=settings.jwt_access_expire_minutes)
    data["iat"] = _now_utc()
    return jwt.encode(data, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_refresh_token(payload: dict) -> str:
    """
    Refresh JWT를 생성한다 (유효기간 7일).

    Args:
        payload: 토큰에 포함할 사용자 정보 (sub, email, role 등)

    Returns:
        str: 서명된 JWT 문자열
    """
    data = payload.copy()
    data["type"] = "refresh"
    data["exp"] = _now_utc() + timedelta(days=settings.jwt_refresh_expire_days)
    data["iat"] = _now_utc()
    return jwt.encode(data, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def verify_token(token: str, expected_type: str) -> Optional[dict]:
    """
    JWT를 검증하고 페이로드를 반환한다.

    Args:
        token: 검증할 JWT 문자열
        expected_type: 기대하는 토큰 타입 ("access" 또는 "refresh")

    Returns:
        dict | None: 유효하면 페이로드 dict, 유효하지 않으면 None
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
        if payload.get("type") != expected_type:
            return None
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None
