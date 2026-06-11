"""
selected.json 369곡에 대해 Melon detail page에서 정확한 발매일(yyyy.mm.dd) 다시 fetch
→ KG의 ms:releasedDate를 진짜 날짜로 patch.
"""
import asyncio
import json
import re
import time
import urllib.request
from pathlib import Path

import httpx

SELECTED = Path("/home/hj/research/sw_engineering/D_backend-agent/curation/selected.json")
UPDATE = "http://localhost:3030/moodia/update"

DT_RE = re.compile(r"<dt>발매일</dt>\s*<dd>([^<]+)</dd>")


def fetch_release_date(melon_song_id: str) -> str:
    """Melon detail page에서 발매일 yyyy.mm.dd 추출 → ISO yyyy-mm-dd."""
    try:
        req = urllib.request.Request(
            f"https://www.melon.com/song/detail.htm?songId={melon_song_id}",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            txt = r.read().decode("utf-8", "ignore")
        m = DT_RE.search(txt)
        if not m:
            return ""
        # "2019.11.18" → "2019-11-18"
        s = m.group(1).strip().replace(".", "-")
        return s if re.match(r"^\d{4}-\d{2}-\d{2}$", s) else ""
    except Exception:
        return ""


async def patch_kg(client: httpx.AsyncClient, csv_id: str, iso_date: str) -> bool:
    update = f"""
PREFIX ms: <http://music-search.org/ontology#>
PREFIX msd: <http://music-search.org/data/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

DELETE {{ msd:song_{csv_id} ms:releasedDate ?old }}
INSERT {{ msd:song_{csv_id} ms:releasedDate "{iso_date}"^^xsd:date }}
WHERE  {{ OPTIONAL {{ msd:song_{csv_id} ms:releasedDate ?old }} }}
"""
    try:
        r = await client.post(UPDATE, content=update.encode("utf-8"),
                              headers={"Content-Type": "application/sparql-update"})
        return r.status_code in (200, 204)
    except Exception:
        return False


async def main():
    selected = json.loads(SELECTED.read_text())
    print(f"[load] {len(selected)} songs", flush=True)

    t0 = time.time()
    n_ok = 0
    n_fail = 0
    async with httpx.AsyncClient(timeout=10) as client:
        for i, (csv_id, c) in enumerate(selected.items(), 1):
            mid = c.get("song_id") or csv_id
            iso = fetch_release_date(str(mid))
            if not iso:
                n_fail += 1
            else:
                c["release_date"] = iso
                ok = await patch_kg(client, csv_id, iso)
                if ok:
                    n_ok += 1
                else:
                    n_fail += 1
            if i % 20 == 0 or i == len(selected):
                elapsed = time.time() - t0
                rate = i / max(elapsed, 1e-3)
                eta = (len(selected) - i) / max(rate, 1e-3)
                print(f"[{i}/{len(selected)}] ok={n_ok} fail={n_fail} | {rate:.1f}/s ETA {eta:.0f}s", flush=True)

    SELECTED.write_text(json.dumps(selected, ensure_ascii=False, indent=2))
    print(f"[done] ok={n_ok} fail={n_fail} in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
