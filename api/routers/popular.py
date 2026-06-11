"""
인기 검색어 라우터.
GET /v1/popular — 검색창 클릭 시 노출할 인기곡/아티스트/무드.
"""

from fastapi import APIRouter, Depends, Query

from api.deps import get_current_user
from integration.kg.sparql_client import popular_terms
from integration.cache import cache_result

router = APIRouter()


@router.get(
    "",
    summary="인기 검색어 (상위 곡 + 아티스트 + 무드)",
)
@cache_result(ttl=600)
async def get_popular(
    limit_songs: int = Query(6, ge=1, le=20),
    current_user: dict = Depends(get_current_user),
) -> dict:
    return await popular_terms(limit_songs=limit_songs)
