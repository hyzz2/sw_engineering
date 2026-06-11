"""
selected.json + 최신 candidates.json의 cover_url을 KG에 일괄 재동기화.
"""
import json
import asyncio
from pathlib import Path

import httpx

SELECTED = Path("/home/hj/research/sw_engineering/D_backend-agent/curation/selected.json")
CANDS = Path("/home/hj/research/sw_engineering/B_ml-kg-support-agent/data_expansion/v3/melon_candidates.json")
UPDATE = "http://localhost:3030/moodia/update"


def _esc(s):
    return str(s or "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _latest_cover(cands_for_song, picked_song_id):
    """candidates.json에서 picked song_id의 최신 cover_url 찾기."""
    for c in cands_for_song:
        if str(c.get("song_id")) == str(picked_song_id):
            return c.get("cover_url", "")
    return ""


async def main():
    selected = json.loads(SELECTED.read_text())
    cands = json.loads(CANDS.read_text())
    print(f"[load] selected={len(selected)}")

    # 최신 cover_url로 selected 갱신
    fresh = 0
    for csv_id, picked in selected.items():
        latest = _latest_cover(cands.get(csv_id, {}).get("candidates", []), picked.get("song_id"))
        if latest and latest != picked.get("cover_url"):
            picked["cover_url"] = latest
            fresh += 1
    SELECTED.write_text(json.dumps(selected, ensure_ascii=False, indent=2))
    print(f"[refresh] {fresh} cover_url updated to latest og:image")

    # KG 일괄 patch
    ok, fail = 0, 0
    async with httpx.AsyncClient(timeout=10) as client:
        for csv_id, c in selected.items():
            album_id = str(c.get("album_id") or "")
            album = _esc(c.get("album"))
            cover = _esc(c.get("cover_url"))
            genre = _esc(c.get("genre"))
            ms_song = _esc(c.get("song_id"))
            if not album_id:
                continue
            update = f"""
PREFIX ms: <http://music-search.org/ontology#>
PREFIX msd: <http://music-search.org/data/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

DELETE {{
  msd:song_{csv_id} ms:inAlbum ?old .
  msd:song_{csv_id} ms:albumCoverUrl ?cu .
  msd:song_{csv_id} ms:melonGenre ?g .
  msd:song_{csv_id} ms:melonSongId ?ms .
}}
WHERE {{
  OPTIONAL {{ msd:song_{csv_id} ms:inAlbum ?old }}
  OPTIONAL {{ msd:song_{csv_id} ms:albumCoverUrl ?cu }}
  OPTIONAL {{ msd:song_{csv_id} ms:melonGenre ?g }}
  OPTIONAL {{ msd:song_{csv_id} ms:melonSongId ?ms }}
}};

INSERT DATA {{
  msd:album_{album_id} a ms:Album ;
                       rdfs:label "{album}"@ko ;
                       ms:albumTitle "{album}" ;
                       ms:albumCoverUrl "{cover}" .
  msd:song_{csv_id} ms:inAlbum msd:album_{album_id} ;
                    ms:albumCoverUrl "{cover}" ;
                    ms:melonGenre "{genre}" ;
                    ms:melonSongId "{ms_song}" .
}}
"""
            try:
                r = await client.post(UPDATE, content=update.encode("utf-8"),
                                      headers={"Content-Type": "application/sparql-update"})
                if r.status_code in (200, 204):
                    ok += 1
                else:
                    fail += 1
                    print(f"  [fail {csv_id}] HTTP {r.status_code}")
            except Exception as e:
                fail += 1
                print(f"  [err {csv_id}] {e}")
    print(f"[done] kg patched ok={ok} fail={fail}")


if __name__ == "__main__":
    asyncio.run(main())
