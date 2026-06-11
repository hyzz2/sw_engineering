"""
앨범 이미지 프록시 (Chrome ORB 우회).

GET /v1/cover?u=<melon_url>
  → 같은 origin으로 stream. URL은 cdnimg.melon.co.kr/* 만 허용.
GET /v1/cover/{album_id}
  → 이전 호환을 위해 candidates.json 또는 KG에서 실제 og:image URL을 lookup.
"""
import json
from pathlib import Path
from urllib.parse import unquote, urlparse

import httpx
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response

router = APIRouter()
_CANDIDATES = Path("/home/hj/research/sw_engineering/B_ml-kg-support-agent/data_expansion/v3/melon_candidates.json")


def _allowed(url: str) -> bool:
    try:
        h = urlparse(url).hostname or ""
        return h.endswith("cdnimg.melon.co.kr")
    except Exception:
        return False


async def _stream(url: str) -> Response:
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
            r = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code != 200 or not r.content:
            raise HTTPException(404, "cover not found")
        return Response(
            content=r.content,
            media_type=r.headers.get("Content-Type", "image/jpeg"),
            headers={
                "Cache-Control": "public, max-age=604800",
                "Cross-Origin-Resource-Policy": "same-site",
            },
        )
    except httpx.HTTPError as e:
        raise HTTPException(502, f"upstream error: {e}")


def _lookup_by_album(album_id: str) -> str:
    """album_id로 candidates.json에서 정확한 cover_url 찾기."""
    if not _CANDIDATES.exists():
        return ""
    try:
        d = json.loads(_CANDIDATES.read_text())
    except Exception:
        return ""
    for v in d.values():
        for c in v.get("candidates", []):
            if str(c.get("album_id")) == str(album_id):
                u = c.get("cover_url") or ""
                if _allowed(u):
                    return u
    return ""


@router.get("", include_in_schema=False)
async def get_cover_by_url(u: str = Query(..., description="Melon CDN URL")) -> Response:
    url = unquote(u)
    if not _allowed(url):
        raise HTTPException(400, "only cdnimg.melon.co.kr allowed")
    return await _stream(url)


@router.get("/{album_id}", include_in_schema=False)
async def get_cover_by_album(album_id: str) -> Response:
    if not album_id.isdigit():
        raise HTTPException(400, "album_id must be numeric")
    url = _lookup_by_album(album_id)
    if not url:
        raise HTTPException(404, f"no cover URL for album_id={album_id}")
    return await _stream(url)
