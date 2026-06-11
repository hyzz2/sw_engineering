"""
Melon 메타데이터 스크래핑 — CSV 369곡에 대해 검색→top-K 후보 + 앨범 이미지 URL 수집.
출력 → melon_candidates.json:
  { "<csv_id>": { "csv_title": str, "csv_artist": str, "year": int,
                  "candidates": [
                     {song_id, title, artist, album_id, album, year, genre, cover_url}, ...
                  ]
                } }
"""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

CSV = "/home/hj/research/sw_engineering/project_topic/lyrics_by_year_1964_2023_with_lyric.csv"
OUT = Path(__file__).parent / "melon_candidates.json"
HDR = {"User-Agent": "Mozilla/5.0", "Accept-Language": "ko"}
TOP_K = 5


def _get(url: str, retries: int = 2) -> str:
    for i in range(retries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=12) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception:
            if i == retries:
                return ""
            time.sleep(0.5)
    return ""


_RE_SONGID = re.compile(r"goSongDetail\('(\d+)'\)")
_RE_ALBUMID = re.compile(r"goAlbumDetail\('(\d+)'\)")
_RE_ARTISTID = re.compile(r"goArtistDetail\('(\d+)'\)")
_RE_TITLE_DETAIL = re.compile(r'<div class="song_name">[^<]*<strong[^>]*>[^<]*</strong>([^<]+)</div>', re.S)
_RE_ARTIST_DETAIL = re.compile(r'class="artist"[^>]*>.*?<a[^>]*>([^<]+)</a>', re.S)
_RE_ALBUM_DETAIL = re.compile(r"goAlbumDetail.*?>([^<]+)</a>", re.S)
_RE_GENRE = re.compile(r"<dt>장르</dt>\s*<dd>([^<]+)</dd>", re.S)
_RE_RELEASE = re.compile(r"<dt>발매일</dt>\s*<dd>([^<]+)</dd>", re.S)


def _strip(s: str) -> str:
    return re.sub(r"\s+", " ", str(s).replace("&nbsp;", " ")).strip()


def _cover_url(album_id: str, size: int = 500) -> str:
    """Melon CDN 실제 패턴 (검증):
      - albumId를 zfill(8) → first 3 / mid 2 / last 3 분할
      - 8자리 이상 = cm2/album, 8자리 미만 = cm/album
    예:
      50578    → cm/album/000/50/578/50578_500.jpg
      2702242  → cm/album/027/02/242/2702242_500.jpg
      10346650 → cm2/album/103/46/650/10346650_500.jpg
    """
    if not album_id or not album_id.isdigit():
        return ""
    aid8 = album_id.zfill(8)
    cm = "cm2" if len(album_id) >= 8 else "cm"
    return (
        f"https://cdnimg.melon.co.kr/{cm}/album/images/"
        f"{aid8[:3]}/{aid8[3:5]}/{aid8[5:]}/{album_id}_{size}.jpg"
    )


def search_candidates(query: str, top_k: int = TOP_K) -> list[str]:
    """Melon 검색 결과 페이지에서 곡 ID top-K 추출."""
    url = f"https://www.melon.com/search/song/index.htm?q={urllib.parse.quote(query)}"
    html = _get(url)
    if not html:
        return []
    seen, ids = set(), []
    for m in _RE_SONGID.finditer(html):
        sid = m.group(1)
        if sid not in seen:
            seen.add(sid)
            ids.append(sid)
            if len(ids) >= top_k:
                break
    return ids


def fetch_song_meta(song_id: str) -> dict:
    """곡 상세 페이지에서 메타 추출."""
    url = f"https://www.melon.com/song/detail.htm?songId={song_id}"
    html = _get(url)
    if not html:
        return {}
    title_m = _RE_TITLE_DETAIL.search(html)
    artist_m = _RE_ARTIST_DETAIL.search(html)
    album_m = _RE_ALBUM_DETAIL.search(html)
    album_id_m = _RE_ALBUMID.search(html)
    genre_m = _RE_GENRE.search(html)
    rel_m = _RE_RELEASE.search(html)

    album_id = album_id_m.group(1) if album_id_m else ""
    return {
        "song_id": song_id,
        "title": _strip(title_m.group(1) if title_m else ""),
        "artist": _strip(artist_m.group(1) if artist_m else ""),
        "album_id": album_id,
        "album": _strip(album_m.group(1) if album_m else ""),
        "year": (rel_m.group(1)[:4] if rel_m else ""),
        "genre": _strip(genre_m.group(1) if genre_m else ""),
        "cover_url": _cover_url(album_id),
    }


def main():
    df = pd.read_csv(CSV)
    sub = df[df["year"].between(2019, 2023) & ~df["x_rated"]].dropna(subset=["lyric"])
    sub = sub.drop_duplicates(subset=["id"], keep="first")
    print(f"[load] {len(sub)} songs", flush=True)

    out: dict = {}
    if OUT.exists():
        try:
            out = json.loads(OUT.read_text())
            print(f"[resume] existing {len(out)} entries", flush=True)
        except Exception:
            out = {}

    for n, (_, r) in enumerate(sub.iterrows(), 1):
        cid = str(int(r["id"]))
        if cid in out and len(out[cid].get("candidates", [])) > 0:
            continue
        title = str(r["title"]).strip()
        artist = str(r["artist"]).strip()
        q = f"{artist} {title}"
        ids = search_candidates(q, TOP_K)
        cands = []
        # csv id가 결과에 있으면 우선 포함, 없으면 top-K만
        if cid not in ids:
            ids = [cid] + ids[: TOP_K - 1]
        for sid in ids:
            meta = fetch_song_meta(sid)
            if meta.get("title"):
                cands.append(meta)
            time.sleep(0.15)  # 부하 회피
        out[cid] = {
            "csv_title": title,
            "csv_artist": artist,
            "year": int(r["year"]),
            "candidates": cands,
        }
        if n % 5 == 0 or n == len(sub):
            OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2))
            print(f"[save] {n}/{len(sub)} | last='{title}' candidates={len(cands)}", flush=True)
        time.sleep(0.3)

    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"[done] wrote {len(out)} → {OUT}", flush=True)


if __name__ == "__main__":
    main()
