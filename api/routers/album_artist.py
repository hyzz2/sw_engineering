"""앨범/아티스트 KG 페이지 — Fuseki SPARQL로 검색."""
from fastapi import APIRouter, Depends, HTTPException

from api.deps import get_current_user
from integration.kg.sparql_client import (
    _PREFIXES, _execute_sparql, _v, _short_id, _to_proxy_cover, _mood_ko,
)

router = APIRouter()


@router.get("/album/{album_id}", summary="앨범 정보 + 수록 곡 (KG)")
async def album_detail(album_id: str, current_user: dict = Depends(get_current_user)) -> dict:
    aid = _short_id(album_id)
    if not aid.startswith("album_"):
        raise HTTPException(400, "album_id must start with 'album_'")

    # 앨범 메타 + 수록 곡
    q = f"""{_PREFIXES}
SELECT ?title ?cover ?song ?songTitle ?artist ?moodNode ?songCover ?releasedDate
WHERE {{
  msd:{aid} a ms:Album .
  OPTIONAL {{ msd:{aid} rdfs:label ?title . }}
  OPTIONAL {{ msd:{aid} ms:albumCoverUrl ?cover . }}
  OPTIONAL {{
    ?song ms:inAlbum msd:{aid} ;
          ms:title ?songTitle ;
          ms:performedBy ?a . ?a ms:artistName ?artist .
    OPTIONAL {{ ?song ms:hasMood ?moodNode . }}
    OPTIONAL {{ ?song ms:albumCoverUrl ?songCover . }}
    OPTIONAL {{ ?song ms:releasedDate ?releasedDate . }}
  }}
}}
"""
    raw = await _execute_sparql(q)
    bindings = raw.get("results", {}).get("bindings", [])
    if not bindings:
        raise HTTPException(404, "앨범 없음")

    # 앨범 메타 (첫 binding)
    name = next((_v(b, "title") for b in bindings if _v(b, "title")), aid)
    cover = _to_proxy_cover(next((_v(b, "cover") for b in bindings if _v(b, "cover")), None))

    # 수록 곡 (중복 제거)
    songs_map: dict[str, dict] = {}
    for b in bindings:
        song_uri = _v(b, "song") or ""
        if not song_uri:
            continue
        sid = _short_id(song_uri)
        if sid not in songs_map:
            year_v = _v(b, "releasedDate")
            songs_map[sid] = {
                "song_id": sid,
                "title": _v(b, "songTitle") or sid,
                "artist": _v(b, "artist"),
                "year": int(year_v[:4]) if year_v else None,
                "mood": _mood_ko(_v(b, "moodNode")),
                "cover_url": _to_proxy_cover(_v(b, "songCover")),
            }

    return {
        "album_id": aid,
        "name": name,
        "cover_url": cover,
        "songs": list(songs_map.values()),
    }


@router.get("/artist/{artist_id}", summary="아티스트 정보 + 곡 + 앨범 (KG)")
async def artist_detail(artist_id: str, current_user: dict = Depends(get_current_user)) -> dict:
    aid = _short_id(artist_id)
    if not aid.startswith("artist_"):
        raise HTTPException(400, "artist_id must start with 'artist_'")

    # 아티스트 + 곡 + 앨범
    q = f"""{_PREFIXES}
SELECT ?artistName ?song ?songTitle ?songCover ?moodNode ?releasedDate
       ?albumNode ?albumTitle ?albumCover
WHERE {{
  msd:{aid} a ms:Artist ;
            ms:artistName ?artistName .
  OPTIONAL {{
    ?song ms:performedBy msd:{aid} ;
          ms:title ?songTitle .
    OPTIONAL {{ ?song ms:albumCoverUrl ?songCover . }}
    OPTIONAL {{ ?song ms:hasMood ?moodNode . }}
    OPTIONAL {{ ?song ms:releasedDate ?releasedDate . }}
    OPTIONAL {{
      ?song ms:inAlbum ?albumNode .
      OPTIONAL {{ ?albumNode rdfs:label ?albumTitle . }}
      OPTIONAL {{ ?albumNode ms:albumCoverUrl ?albumCover . }}
    }}
  }}
}}
"""
    raw = await _execute_sparql(q)
    bindings = raw.get("results", {}).get("bindings", [])
    if not bindings:
        raise HTTPException(404, "아티스트 없음")

    artist_name = next((_v(b, "artistName") for b in bindings if _v(b, "artistName")), aid)

    songs_map: dict[str, dict] = {}
    albums_map: dict[str, dict] = {}
    for b in bindings:
        song_uri = _v(b, "song") or ""
        if song_uri:
            sid = _short_id(song_uri)
            if sid not in songs_map:
                year_v = _v(b, "releasedDate")
                songs_map[sid] = {
                    "song_id": sid,
                    "title": _v(b, "songTitle") or sid,
                    "artist": artist_name,
                    "year": int(year_v[:4]) if year_v else None,
                    "mood": _mood_ko(_v(b, "moodNode")),
                    "cover_url": _to_proxy_cover(_v(b, "songCover")),
                }
        album_uri = _v(b, "albumNode") or ""
        if album_uri:
            alid = _short_id(album_uri)
            if alid not in albums_map:
                albums_map[alid] = {
                    "album_id": alid,
                    "name": _v(b, "albumTitle") or alid,
                    "cover_url": _to_proxy_cover(_v(b, "albumCover")),
                }

    return {
        "artist_id": aid,
        "name": artist_name,
        "songs": list(songs_map.values()),
        "albums": list(albums_map.values()),
    }
