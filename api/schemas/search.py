"""
검색 관련 Pydantic 요청/응답 스키마.
SearchResult 는 songs / nodes / edges 를 모두 포함해
C 프론트엔드의 그래프 시각화에 바로 사용할 수 있다.
"""

from typing import Optional
from pydantic import BaseModel, Field

from api.schemas.song import SongSummary, GraphNode, GraphEdge


class SearchQuery(BaseModel):
    """검색 쿼리 파라미터 스키마 (GET /v1/search 쿼리스트링)."""

    q: str = Field(..., min_length=1, max_length=200, description="검색 키워드")
    year: Optional[int] = Field(None, ge=1900, le=2100, description="발매 연도 필터")
    month: Optional[int] = Field(None, ge=1, le=12, description="발매 월 필터")
    genre: Optional[str] = Field(None, max_length=50, description="장르 필터 (예: 발라드)")
    mood: Optional[str] = Field(None, max_length=50, description="감정/분위기 필터 (예: 슬픔)")
    artist: Optional[str] = Field(None, max_length=100, description="아티스트 이름 필터")
    album: Optional[str] = Field(None, max_length=100, description="앨범명 필터")
    limit: int = Field(20, ge=1, le=100, description="반환할 최대 곡 수")
    offset: int = Field(0, ge=0, description="페이지네이션 오프셋")

    model_config = {
        "json_schema_extra": {
            "example": {
                "q": "봄날",
                "genre": "발라드",
                "mood": "슬픔",
                "year": 2017,
                "limit": 20,
                "offset": 0,
            }
        }
    }


class SearchResult(BaseModel):
    """검색 결과 응답 스키마."""

    songs: list[SongSummary] = Field(default_factory=list, description="매칭된 곡 목록 (요약)")
    nodes: list[GraphNode] = Field(
        default_factory=list, description="그래프 노드 목록 (시각화용)"
    )
    edges: list[GraphEdge] = Field(
        default_factory=list, description="그래프 엣지 목록 (시각화용)"
    )
    total: int = Field(0, description="전체 결과 수 (페이지네이션용)")
    query_time_ms: float = Field(0.0, description="서버 측 쿼리 소요 시간(ms)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "songs": [],
                "nodes": [],
                "edges": [],
                "total": 0,
                "query_time_ms": 123.4,
            }
        }
    }


class AutocompleteResult(BaseModel):
    """자동완성 응답 스키마 (≤300ms 목표)."""

    suggestions: list[str] = Field(
        default_factory=list,
        description="자동완성 후보 문자열 목록 (최대 10개)",
    )
    nodes: list[GraphNode] = Field(
        default_factory=list,
        description="후보와 매칭된 그래프 노드 목록",
    )
