"""
검색 라우터.
GET /v1/search?q=&year=&genre=&mood= — 키워드 + 다중 필터 검색

성능 목표: 동시 100명 기준 95pct 응답 1.5초 이내 (Product Backlog 비기능 요구사항)
Redis 캐시 TTL 5분 적용.
"""

from fastapi import APIRouter, Depends, Query
from typing import Optional

from api.schemas.search import SearchResult
from api.deps import get_current_user
from integration.kg.sparql_client import search_songs
from integration.cache import cache_result

router = APIRouter()


@router.get(
    "",
    response_model=SearchResult,
    summary="키워드·필터 검색",
)
@cache_result(ttl=300)
async def search(
    q: str = Query(..., min_length=1, max_length=200, description="검색 키워드"),
    year: Optional[int] = Query(None, ge=1900, le=2100, description="발매 연도 필터"),
    month: Optional[int] = Query(None, ge=1, le=12, description="발매 월 필터"),
    genre: Optional[str] = Query(None, max_length=50, description="장르 필터"),
    mood: Optional[str] = Query(None, max_length=50, description="감정/분위기 필터"),
    artist: Optional[str] = Query(None, max_length=100, description="아티스트 필터"),
    album: Optional[str] = Query(None, max_length=100, description="앨범 필터"),
    limit: int = Query(20, ge=1, le=100, description="최대 반환 수"),
    offset: int = Query(0, ge=0, description="페이지네이션 오프셋"),
    current_user: dict = Depends(get_current_user),
) -> SearchResult:
    """
    텍스트 키워드를 SPARQL로 그래프 노드에 매핑하고
    장르·연도·BPM·분위기 등 다중 필터(AND 조건)를 적용하여 결과를 반환한다.

    - **q**: 검색어 (필수)
    - **year/month**: 발매 연도·월 필터
    - **genre**: 장르 (예: 발라드, 힙합)
    - **mood**: 감정/분위기 (예: 슬픔, 설렘)
    - **artist**: 아티스트 이름
    - **album**: 앨범명
    - **limit/offset**: 페이지네이션

    응답: `{songs, nodes, edges, total, query_time_ms}`
    """
    result = await search_songs(
        keyword=q,
        year=year,
        month=month,
        genre=genre,
        mood=mood,
        artist=artist,
        album=album,
        limit=limit,
        offset=offset,
    )
    return result
