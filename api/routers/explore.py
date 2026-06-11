"""
그래프 탐색 라우터.
GET /v1/explore/{node_id}?depth=N — 관계 기반 N-hop 탐색

성능 목표: 3-hop 이내 3초 완료 (Product Backlog 비기능 요구사항)
Redis 캐시 TTL 5분 적용.
"""

from fastapi import APIRouter, Depends, Query

from api.schemas.search import SearchResult
from api.deps import get_current_user
from integration.kg.sparql_client import explore_graph
from integration.cache import cache_result

router = APIRouter()


@router.get(
    "",
    response_model=SearchResult,
    summary="N-hop 그래프 탐색 (3-hop 3초 목표)",
)
@cache_result(ttl=300)
async def explore(
    node_id: str = Query(
        ...,
        description="탐색 시작 노드 KG URI (예: http://music-search.org/data/song_dawn_chaser)",
    ),
    depth: int = Query(
        1,
        ge=1,
        le=3,
        description="탐색 홉 수 (1~3, 기본 1). 3-hop 초과 시 서버 측 차단.",
    ),
    relation: str | None = Query(
        None,
        description="필터할 관계 타입 (예: PERFORMED_BY, HAS_GENRE). 미지정 시 전체 관계",
    ),
    current_user: dict = Depends(get_current_user),
) -> SearchResult:
    """
    지정한 노드에서 N-hop까지 연결된 노드·엣지를 탐색하여 반환한다.
    그래프 시각화 화면에서 노드 클릭 시 호출된다.

    - **node_id**: 시작 노드의 KG URI (URL 인코딩 필요)
    - **depth**: 탐색 깊이 (최대 3)
    - **relation**: 특정 관계만 필터 (선택)

    응답: `{songs, nodes, edges, total, query_time_ms}`
    """
    result = await explore_graph(
        node_id=node_id,
        depth=depth,
        relation=relation,
    )
    return result
