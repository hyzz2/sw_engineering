"""
인증 관련 Pydantic 요청/응답 스키마.
C 프론트엔드가 이 스키마를 기준으로 api_client.dart를 생성한다.
"""

from pydantic import BaseModel, Field


class SignupRequest(BaseModel):
    """회원가입 요청 — email 필드명은 호환을 위해 유지 (실제는 아이디)."""

    email: str = Field(..., min_length=3, max_length=50, description="사용자 아이디 (3~50자)")
    password: str = Field(
        ...,
        min_length=8,
        max_length=128,
        description="비밀번호 (최소 8자)",
    )
    nickname: str = Field(
        ...,
        min_length=2,
        max_length=30,
        description="닉네임 (2~30자)",
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "moodia_fan",
                "password": "Str0ngP@ss!",
                "nickname": "뮤직팬",
            }
        }
    }


class LoginRequest(BaseModel):
    """로그인 요청 — email 필드명은 호환을 위해 유지 (실제는 아이디)."""

    email: str = Field(..., min_length=3, max_length=50, description="사용자 아이디")
    password: str = Field(..., description="비밀번호")

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "user@example.com",
                "password": "Str0ngP@ss!",
            }
        }
    }


class TokenPair(BaseModel):
    """JWT 토큰 쌍 응답 스키마."""

    access_token: str = Field(..., description="Access JWT (유효기간 15분)")
    refresh_token: str = Field(..., description="Refresh JWT (유효기간 7일)")
    token_type: str = Field("bearer", description="토큰 타입 (항상 'bearer')")

    model_config = {
        "json_schema_extra": {
            "example": {
                "access_token": "eyJhbGci...",
                "refresh_token": "eyJhbGci...",
                "token_type": "bearer",
            }
        }
    }


class RefreshRequest(BaseModel):
    """토큰 갱신 요청 스키마."""

    refresh_token: str = Field(..., description="유효한 Refresh JWT")


class MessageResponse(BaseModel):
    """단순 메시지 응답 (로그아웃 등)."""

    message: str = Field(..., description="처리 결과 메시지")
