"""
플레이리스트 라우터 — SQLite 기반 (제목·이미지·설명·감정 캡션).
"""
from fastapi import APIRouter, Body, Depends, HTTPException

from api.schemas.song import MessageResponse
from api.deps import get_current_user
from auth.user_db import (
    create_playlist, list_playlists, get_playlist, update_playlist, delete_playlist,
    add_song_to_playlist,
)

router = APIRouter()


def _user_id(current_user: dict) -> int:
    sub = current_user.get("sub") or "0"
    try:
        return int(sub)
    except (TypeError, ValueError):
        return 0


@router.get("", summary="내 플레이리스트 목록")
async def list_my_playlists(current_user: dict = Depends(get_current_user)) -> dict:
    uid = _user_id(current_user)
    return {"items": list_playlists(uid) if uid else []}


@router.get("/{pid}", summary="플레이리스트 상세")
async def get_one(pid: int, current_user: dict = Depends(get_current_user)) -> dict:
    p = get_playlist(pid)
    if not p:
        raise HTTPException(404, "not found")
    if not p["is_public"] and p["user_id"] != _user_id(current_user):
        raise HTTPException(403, "비공개 플레이리스트")
    return p


@router.post("", summary="플레이리스트 생성")
async def create_one(
    body: dict = Body(...),
    current_user: dict = Depends(get_current_user),
) -> dict:
    uid = _user_id(current_user)
    if uid == 0:
        raise HTTPException(401, "로그인이 필요합니다")
    name = (body.get("name") or "").strip()
    if not name:
        raise HTTPException(400, "name required")
    return create_playlist(
        uid,
        name=name,
        description=body.get("description") or "",
        cover_url=body.get("cover_url") or "",
        emotion=body.get("emotion") or "",
        is_public=bool(body.get("is_public") or False),
    )


@router.patch("/{pid}", summary="플레이리스트 수정")
async def update_one(
    pid: int,
    body: dict = Body(...),
    current_user: dict = Depends(get_current_user),
) -> dict:
    uid = _user_id(current_user)
    res = update_playlist(pid, uid, **body)
    if not res:
        raise HTTPException(404, "not found / 권한 없음")
    return res


@router.delete("/{pid}", response_model=MessageResponse, summary="플레이리스트 삭제")
async def delete_one(pid: int, current_user: dict = Depends(get_current_user)) -> MessageResponse:
    uid = _user_id(current_user)
    if not delete_playlist(pid, uid):
        raise HTTPException(404, "not found / 권한 없음")
    return MessageResponse(message="삭제되었습니다")


@router.post("/{pid}/songs", summary="플레이리스트에 곡 추가")
async def add_song(
    pid: int,
    body: dict = Body(...),
    current_user: dict = Depends(get_current_user),
) -> dict:
    uid = _user_id(current_user)
    sid = (body.get("song_id") or "").strip()
    if not sid:
        raise HTTPException(400, "song_id required")
    p = add_song_to_playlist(pid, uid, sid)
    if not p:
        raise HTTPException(404, "not found / 권한 없음")
    return p
