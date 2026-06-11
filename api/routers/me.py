"""현재 사용자 정보 — 마이페이지 닉네임/사진/비번 변경."""
from fastapi import APIRouter, Body, Depends, HTTPException

from api.deps import get_current_user
from auth.user_db import get_user_by_id, update_user

router = APIRouter()


def _uid(current_user: dict) -> int:
    try:
        return int(current_user.get("sub") or "0")
    except (TypeError, ValueError):
        return 0


@router.get("", summary="현재 로그인 사용자 정보")
async def me(current_user: dict = Depends(get_current_user)) -> dict:
    uid = _uid(current_user)
    if uid > 0:
        u = get_user_by_id(uid)
        if u:
            return {
                "id": u["id"],
                "email": u["email"],
                "nickname": u["nickname"],
                "avatar_url": u.get("avatar_url") or "",
                "role": u["role"],
            }
    return {
        "id": 0,
        "email": current_user.get("email", ""),
        "nickname": current_user.get("nickname", "익명"),
        "avatar_url": "",
        "role": current_user.get("role", "user"),
    }


@router.patch("", summary="내 정보 수정 (닉네임·비번·사진)")
async def update_me(
    body: dict = Body(...),
    current_user: dict = Depends(get_current_user),
) -> dict:
    uid = _uid(current_user)
    if uid == 0:
        raise HTTPException(401, "로그인이 필요합니다")
    nickname = body.get("nickname")
    password = body.get("password")
    avatar_url = body.get("avatar_url")
    if nickname is not None and (len(nickname.strip()) < 2 or len(nickname) > 30):
        raise HTTPException(400, "닉네임은 2~30자")
    if password is not None and len(password) < 8:
        raise HTTPException(400, "비밀번호는 8자 이상")
    update_user(uid, nickname=nickname, password=password, avatar_url=avatar_url)
    u = get_user_by_id(uid)
    return {
        "id": u["id"],
        "email": u["email"],
        "nickname": u["nickname"],
        "avatar_url": u.get("avatar_url") or "",
        "role": u["role"],
    }
