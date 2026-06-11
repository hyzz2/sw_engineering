"""
검색 추론 라우터: 오타 교정 + 연관 검색어.
GET /v1/suggest?q= — KG 라벨 fuzzy + 1-hop 연관어
"""

from fastapi import APIRouter, Depends, Query

from api.schemas.song import SuggestResult
from api.deps import get_current_user
from integration.kg.sparql_client import suggest as kg_suggest
from integration.cache import cache_result

router = APIRouter()


@router.get(
    "",
    response_model=SuggestResult,
    summary="오타 교정 + 연관 검색어 (KG 추론)",
)
@cache_result(ttl=120)
async def suggest_endpoint(
    q: str = Query(..., min_length=1, max_length=100, description="검색 질의"),
    k: int = Query(5, ge=1, le=10, description="후보 최대 개수"),
    current_user: dict = Depends(get_current_user),
) -> SuggestResult:
    """
    `q`가 KG에 정확/부분 매칭되면 → `related` 1-hop 연관 검색어를 반환.
    매칭 없으면 → Levenshtein 유사도(difflib)로 가장 가까운 라벨을 `corrected`로 추천.
    """
    return await kg_suggest(q, k=k)
