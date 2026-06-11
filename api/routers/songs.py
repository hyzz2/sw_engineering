"""
곡 메타데이터 라우터.
GET /v1/songs/{song_id} — 풀 메타+가사문장+감정분포
"""

from fastapi import APIRouter, Depends, HTTPException, status

from api.schemas.song import SongDetail, SongCreate, MessageResponse
from api.deps import get_current_user, get_current_admin
from integration.kg.sparql_client import get_song_detail
from integration.cache import cache_result

router = APIRouter()


@router.get(
    "/{song_id}",
    response_model=SongDetail,
    summary="곡 상세 조회 (메타+가사문장+감정분포)",
)
@cache_result(ttl=300)
async def get_song(
    song_id: str,
    current_user: dict = Depends(get_current_user),
) -> SongDetail:
    """
    KG에서 곡 메타+모든 가사 문장+B 모델 감정 분포를 조회.

    - **song_id**: KG 노드 식별자 (예: `song_32183386`)
    """
    detail = await get_song_detail(song_id)
    if detail is None:
        raise HTTPException(status_code=404, detail=f"song not found: {song_id}")
    return detail


@router.post(
    "",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="곡 등록 (관리자 전용)",
)
async def create_song(body: SongCreate, admin: dict = Depends(get_current_admin)) -> MessageResponse:
    raise HTTPException(status_code=501, detail="곡 등록은 향후 스프린트에서 구현")
