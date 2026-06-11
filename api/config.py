"""
애플리케이션 환경변수 설정 모듈.
pydantic-settings 를 사용해 .env 파일 또는 OS 환경변수에서 값을 읽는다.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Moodia FastAPI 백엔드 전역 설정."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── JWT ──────────────────────────────────────────────
    jwt_secret: str = Field(..., description="JWT 서명에 사용하는 비밀키 (환경변수 필수)")
    jwt_algorithm: str = Field("HS256", description="JWT 알고리즘")
    jwt_access_expire_minutes: int = Field(15, description="Access 토큰 유효 시간(분)")
    jwt_refresh_expire_days: int = Field(7, description="Refresh 토큰 유효 시간(일)")

    # ── Redis ─────────────────────────────────────────────
    redis_url: str = Field("redis://localhost:6379/0", description="Redis 연결 URL")
    cache_ttl_seconds: int = Field(300, description="기본 캐시 TTL (5분)")

    # ── SPARQL (A의 Fuseki 엔드포인트) ────────────────────
    sparql_endpoint: str = Field(
        "http://localhost:3030/moodia/sparql",
        description="A 에이전트가 운영하는 Fuseki SPARQL 쿼리 엔드포인트",
    )
    sparql_timeout_seconds: int = Field(10, description="SPARQL 요청 타임아웃(초)")

    # ── PostgreSQL ────────────────────────────────────────
    database_url: str = Field(
        "postgresql+asyncpg://moodia:moodia@localhost:5432/moodia",
        description="AsyncPG 기반 PostgreSQL 연결 URL",
    )

    # ── ML 서비스 (B의 추론 서버) ─────────────────────────
    ml_service_url: str = Field(
        "http://localhost:8001",
        description="B 에이전트가 운영하는 ML 추론 서버 URL",
    )
    ml_timeout_seconds: int = Field(15, description="ML 서비스 요청 타임아웃(초)")

    # ── 서버 ──────────────────────────────────────────────
    app_env: str = Field("development", description="실행 환경 (development/production)")
    allowed_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:8080"],
        description="CORS 허용 출처 목록",
    )

    # ── 로그인 잠금 ───────────────────────────────────────
    login_max_attempts: int = Field(5, description="최대 로그인 실패 횟수")
    login_lockout_seconds: int = Field(600, description="잠금 지속 시간(초, 기본 10분)")


settings = Settings()
