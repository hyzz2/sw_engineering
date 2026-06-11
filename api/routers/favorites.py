"""
즐겨찾기 라우터 — KG song_id (string) 기반.
"""
from fastapi import APIRouter, Depends, HTTPException, status

from api.schemas.song import MessageResponse, SongSummary
from api.deps import get_current_user
from auth.user_db import (
    add_favorite as _add,
    remove_favorite as _remove,
    list_favorites as _list,
    is_favorite as _is_fav,
)
from integration.kg.sparql_client import get_song_detail

router = APIRouter()


def _user_id(current_user: dict) -> int:
    sub = current_user.get("sub") or current_user.get("id") or "0"
    try:
        return int(sub)
    except (TypeError, ValueError):
        return 0


@router.get("", response_model=list[SongSummary], summary="내 즐겨찾기 목록")
async def list_my_favorites(current_user: dict = Depends(get_current_user)) -> list[SongSummary]:
    uid = _user_id(current_user)
    if uid == 0:
        return []
    ids = _list(uid)
    out: list[SongSummary] = []
    for sid in ids:
        d = await get_song_detail(sid)
        if d:
            out.append(SongSummary(
                song_id=d.song_id, title=d.title, artist=d.artist, year=d.year,
                mood=d.mood_distribution.dominant,
                sentence_count=len(d.sentences),
                cover_url=d.cover_url,
            ))
    return out


@router.get("/check/{song_id}", summary="해당 곡이 내 즐겨찾기인지")
async def check_favorite(song_id: str, current_user: dict = Depends(get_current_user)) -> dict:
    uid = _user_id(current_user)
    return {"song_id": song_id, "is_favorite": _is_fav(uid, song_id) if uid else False}


@router.post("/{song_id}", response_model=MessageResponse,
             status_code=status.HTTP_201_CREATED, summary="즐겨찾기 추가")
async def add_my_favorite(song_id: str, current_user: dict = Depends(get_current_user)) -> MessageResponse:
    uid = _user_id(current_user)
    if uid == 0:
        raise HTTPException(401, "로그인이 필요합니다")
    _add(uid, song_id)
    return MessageResponse(message="추가되었습니다")


@router.delete("/{song_id}", response_model=MessageResponse, summary="즐겨찾기 제거")
async def remove_my_favorite(song_id: str, current_user: dict = Depends(get_current_user)) -> MessageResponse:
    uid = _user_id(current_user)
    if uid == 0:
        raise HTTPException(401, "로그인이 필요합니다")
    _remove(uid, song_id)
    return MessageResponse(message="제거되었습니다")
