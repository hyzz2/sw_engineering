"""
소셜 라우터 — 팔로우 + 스토리 + 사용자 검색.
"""
from fastapi import APIRouter, Body, Depends, HTTPException

from api.deps import get_current_user
from auth.user_db import (
    follow as _follow,
    unfollow as _unfollow,
    is_following,
    list_followers,
    list_followings,
    follow_counts,
    search_users,
    create_story,
    feed_stories,
    get_user_by_id,
)
from integration.kg.sparql_client import get_song_detail

router = APIRouter()


def _uid(current_user: dict) -> int:
    try:
        return int(current_user.get("sub") or "0")
    except (TypeError, ValueError):
        return 0


# ── 사용자 ────────────────────────────────────────────────────────────────

@router.get("/users/search", summary="사용자 검색 (닉네임/아이디)")
async def search(q: str = "", limit: int = 20,
                 current_user: dict = Depends(get_current_user)) -> dict:
    me = _uid(current_user)
    if not q.strip():
        return {"items": []}
    items = search_users(q.strip(), limit=limit)
    # 본인 제외
    items = [u for u in items if u["id"] != me]
    return {"items": items}


@router.get("/users/{user_id}", summary="사용자 공개 프로필 (이메일/비번 제외)")
async def user_profile(user_id: int, current_user: dict = Depends(get_current_user)) -> dict:
    from auth.user_db import list_playlists, _DB_PATH
    import sqlite3
    u = get_user_by_id(user_id)
    if not u:
        raise HTTPException(404, "사용자 없음")
    me = _uid(current_user)
    counts = follow_counts(user_id)

    # 공개 플레이리스트만 (is_public=1)
    public_playlists = [p for p in list_playlists(user_id) if p["is_public"]]

    # 24시간 이내 스토리 (이 사용자가 올린 것 — 공개 정책상 누구나 볼 수 있음)
    with sqlite3.connect(_DB_PATH) as c:
        c.row_factory = sqlite3.Row
        rows = c.execute(
            """SELECT id, song_id, message, created_at FROM stories
               WHERE user_id=? AND created_at >= datetime('now', '-24 hours')
               ORDER BY created_at DESC""", (user_id,)).fetchall()
    stories_raw = [dict(r) for r in rows]
    # 곡 메타 enrich
    stories = []
    for s in stories_raw:
        d = await get_song_detail(s["song_id"])
        stories.append({
            **s,
            "song_title": d.title if d else s["song_id"],
            "song_artist": d.artist if d else None,
            "cover_url": d.cover_url if d else None,
        })

    return {
        "id": u["id"],
        "nickname": u["nickname"],
        "avatar_url": u.get("avatar_url") or "",
        "followers": counts["followers"],
        "followings": counts["followings"],
        "is_following": is_following(me, user_id) if me else False,
        "is_self": me == user_id,
        "public_playlists": public_playlists,
        "stories": stories,
    }


# ── 팔로우 ────────────────────────────────────────────────────────────────

@router.post("/follow/{user_id}", summary="팔로우")
async def follow_user(user_id: int, current_user: dict = Depends(get_current_user)) -> dict:
    me = _uid(current_user)
    if me == 0:
        raise HTTPException(401, "로그인이 필요합니다")
    if me == user_id:
        raise HTTPException(400, "자기 자신은 팔로우할 수 없습니다")
    _follow(me, user_id)
    return {"ok": True}


@router.delete("/follow/{user_id}", summary="언팔로우")
async def unfollow_user(user_id: int, current_user: dict = Depends(get_current_user)) -> dict:
    me = _uid(current_user)
    if me == 0:
        raise HTTPException(401, "로그인이 필요합니다")
    _unfollow(me, user_id)
    return {"ok": True}


@router.get("/me/followers", summary="내 팔로워")
async def my_followers(current_user: dict = Depends(get_current_user)) -> dict:
    me = _uid(current_user)
    return {"items": list_followers(me) if me else []}


@router.get("/me/followings", summary="내가 팔로우하는 사람")
async def my_followings(current_user: dict = Depends(get_current_user)) -> dict:
    me = _uid(current_user)
    return {"items": list_followings(me) if me else []}


# ── 스토리 ────────────────────────────────────────────────────────────────

@router.post("/stories", summary="스토리 작성 (24시간 노출)")
async def post_story(
    body: dict = Body(...),
    current_user: dict = Depends(get_current_user),
) -> dict:
    me = _uid(current_user)
    if me == 0:
        raise HTTPException(401, "로그인이 필요합니다")
    sid = (body.get("song_id") or "").strip()
    if not sid:
        raise HTTPException(400, "song_id required")
    msg = (body.get("message") or "").strip()[:200]
    return create_story(me, sid, msg)


@router.get("/stories/feed", summary="팔로우 피드 (24시간 이내)")
async def feed(
    hours: int = 24,
    current_user: dict = Depends(get_current_user),
) -> dict:
    me = _uid(current_user)
    if me == 0:
        return {"items": []}
    raw = feed_stories(me, hours=hours)
    # 곡 정보 enrich (cover_url, title, artist)
    out = []
    for s in raw:
        d = await get_song_detail(s["song_id"])
        out.append({
            **s,
            "song_title": d.title if d else s["song_id"],
            "song_artist": d.artist if d else None,
            "cover_url": d.cover_url if d else None,
        })
    return {"items": out}
