"""
추가 기능 라우터 — 알림 / 통계 / 무드 챌린지 / 플레이리스트 협업자.
"""
import json
from datetime import date
from collections import Counter

from fastapi import APIRouter, Body, Depends, HTTPException

from api.deps import get_current_user
from auth.user_db import (
    list_notifications, mark_notification_read, unread_count,
    set_today_mood, get_today_mood, mood_history,
    add_collaborator, list_collaborators, remove_collaborator,
    list_favorites, list_playlists, get_playlist, add_notification,
)
from integration.kg.sparql_client import get_song_detail, search_songs

router = APIRouter()


def _uid(current_user: dict) -> int:
    try:
        return int(current_user.get("sub") or "0")
    except (TypeError, ValueError):
        return 0


# ── 알림 ──────────────────────────────────────────────────────────────────

@router.get("/notifications", summary="내 알림 목록")
async def my_notifications(current_user: dict = Depends(get_current_user)) -> dict:
    uid = _uid(current_user)
    if uid == 0:
        return {"items": [], "unread": 0}
    return {"items": list_notifications(uid), "unread": unread_count(uid)}


@router.get("/notifications/unread_count", summary="안 읽은 알림 개수")
async def unread(current_user: dict = Depends(get_current_user)) -> dict:
    uid = _uid(current_user)
    return {"count": unread_count(uid) if uid else 0}


@router.post("/notifications/{nid}/read", summary="알림 읽음 처리")
async def read_notif(nid: int, current_user: dict = Depends(get_current_user)) -> dict:
    uid = _uid(current_user)
    if uid == 0:
        raise HTTPException(401)
    mark_notification_read(uid, nid)
    return {"ok": True}


# ── 통계 대시보드 ─────────────────────────────────────────────────────────

@router.get("/me/stats", summary="내 음악 통계 (좋아요+플레이리스트 기반)")
async def my_stats(current_user: dict = Depends(get_current_user)) -> dict:
    uid = _uid(current_user)
    if uid == 0:
        return {"total_songs": 0, "moods": {}, "genres": {}, "artists": {}}
    # 즐겨찾기 + 플레이리스트의 곡 모두 모음
    fav_ids = list_favorites(uid)
    pl_ids: list[str] = []
    for p in list_playlists(uid):
        pl_ids.extend(p.get("song_ids", []))
    all_ids = list(set(fav_ids + pl_ids))

    mood_counter: Counter = Counter()
    genre_counter: Counter = Counter()
    artist_counter: Counter = Counter()

    for sid in all_ids[:80]:  # cap 80곡 처리
        d = await get_song_detail(sid)
        if not d:
            continue
        if d.mood_distribution.dominant:
            mood_counter[d.mood_distribution.dominant] += 1
        for g in d.genres:
            genre_counter[g] += 1
        if d.artist:
            artist_counter[d.artist] += 1

    return {
        "total_songs": len(all_ids),
        "moods": dict(mood_counter.most_common()),
        "genres": dict(genre_counter.most_common(5)),
        "artists": dict(artist_counter.most_common(5)),
    }


# ── 무드 챌린지 ───────────────────────────────────────────────────────────

@router.get("/challenge/today", summary="오늘의 무드 챌린지 (선택한 무드 + 추천 5곡)")
async def today_challenge(current_user: dict = Depends(get_current_user)) -> dict:
    uid = _uid(current_user)
    today = date.today().isoformat()
    chosen = get_today_mood(uid, today) if uid else None
    suggestions = []
    if chosen:
        # 선택한 무드의 곡 5개 추천
        res = await search_songs(keyword="", mood=chosen, limit=5)
        suggestions = [{"song_id": s.song_id, "title": s.title, "artist": s.artist,
                        "cover_url": s.cover_url, "mood": s.mood} for s in res.songs]
    return {
        "date": today,
        "mood": chosen,
        "history": mood_history(uid, days=30) if uid else [],
        "suggestions": suggestions,
    }


@router.post("/challenge/mood", summary="오늘 무드 선택")
async def set_mood(body: dict = Body(...), current_user: dict = Depends(get_current_user)) -> dict:
    uid = _uid(current_user)
    if uid == 0:
        raise HTTPException(401)
    mood = (body.get("mood") or "").strip()
    if mood not in ["기쁨", "슬픔", "분노", "불안", "상처", "당황"]:
        raise HTTPException(400, "지원하지 않는 무드")
    today = date.today().isoformat()
    set_today_mood(uid, today, mood)
    return {"date": today, "mood": mood}


# ── 플레이리스트 협업자 ──────────────────────────────────────────────────

@router.get("/playlists/{pid}/collaborators", summary="협업자 목록")
async def get_collabs(pid: int, current_user: dict = Depends(get_current_user)) -> dict:
    return {"items": list_collaborators(pid)}


@router.post("/playlists/{pid}/collaborators/{user_id}", summary="협업자 추가")
async def add_collab(pid: int, user_id: int, current_user: dict = Depends(get_current_user)) -> dict:
    me = _uid(current_user)
    p = get_playlist(pid)
    if not p:
        raise HTTPException(404, "플레이리스트 없음")
    if p["user_id"] != me:
        raise HTTPException(403, "소유자만 협업자를 추가할 수 있습니다")
    if user_id == me:
        raise HTTPException(400, "자기 자신은 협업자로 추가할 수 없습니다")
    add_collaborator(pid, user_id)
    add_notification(user_id, "playlist_invite",
                     f"플레이리스트 '{p['name']}'에 초대되었습니다.", "",
                     f"/playlist/{pid}")
    return {"ok": True}


@router.delete("/playlists/{pid}/collaborators/{user_id}", summary="협업자 제거")
async def remove_collab(pid: int, user_id: int, current_user: dict = Depends(get_current_user)) -> dict:
    me = _uid(current_user)
    p = get_playlist(pid)
    if not p:
        raise HTTPException(404)
    if p["user_id"] != me and user_id != me:
        raise HTTPException(403)
    remove_collaborator(pid, user_id)
    return {"ok": True}
