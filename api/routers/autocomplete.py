"""
자동완성 라우터.
GET /v1/autocomplete?prefix= — 입력 중 그래프 노드 기반 자동완성 후보 제시

성능 목표: 응답 300ms 이내 (Product Backlog 비기능 요구사항)
Redis 캐시 TTL 60초 적용 (자동완성은 빠른 만료 필요).
"""

from fastapi import APIRouter, Depends, Query

from api.schemas.search import AutocompleteResult
from api.deps import get_current_user
from integration.kg.sparql_client import autocomplete_nodes
from integration.cache import cache_result

router = APIRouter()


# 자동완성은 최대 응답 300ms 목표 — Redis 캐시 TTL 60초
@router.get(
    "",
    response_model=AutocompleteResult,
    summary="자동완성 후보 조회 (≤300ms 목표)",
)
@cache_result(ttl=60)
async def autocomplete(
    prefix: str = Query(
        ...,
        min_length=1,
        max_length=50,
        description="자동완성 접두사 (사용자가 입력 중인 텍스트)",
    ),
    limit: int = Query(10, ge=1, le=20, description="최대 후보 수 (기본 10)"),
    current_user: dict = Depends(get_current_user),
) -> AutocompleteResult:
    """
    사용자가 검색창에 입력하는 동안 300ms 이내에
    그래프 노드(곡명·아티스트·장르·앨범 등) 기반 자동완성 후보를 반환한다.

    - **prefix**: 현재 입력 중인 텍스트
    - **limit**: 반환할 최대 후보 수 (기본 10, 최대 20)

    응답: `{suggestions: [...], nodes: [...]}`
    """
    result = await autocomplete_nodes(prefix=prefix, limit=limit)
    return result
