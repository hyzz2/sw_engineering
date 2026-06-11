"""
candidates.json의 모든 후보에 대해 og:image를 다시 fetch하여 정확한 cover_url 채우기.
"""
import json
import re
import time
import urllib.request
from pathlib import Path

P = Path("/home/hj/research/sw_engineering/B_ml-kg-support-agent/data_expansion/v3/melon_candidates.json")
OG = re.compile(r'<meta property="og:image" content="([^"]+)"')


def og_image(song_id: str) -> str:
    url = f"https://www.melon.com/song/detail.htm?songId={song_id}"
    try:
        with urllib.request.urlopen(
            urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}),
            timeout=10,
        ) as r:
            t = r.read().decode("utf-8", "ignore")
        m = OG.search(t)
        if m:
            return m.group(1).split("?")[0]  # cache-busting hash 제거
    except Exception:
        pass
    return ""


def main():
    d = json.loads(P.read_text())
    total = sum(len(v["candidates"]) for v in d.values())
    n = 0
    t0 = time.time()
    for sid, v in d.items():
        for c in v["candidates"]:
            real = og_image(c["song_id"])
            if real:
                c["cover_url"] = real
            n += 1
            if n % 25 == 0 or n == total:
                elapsed = time.time() - t0
                rate = n / max(elapsed, 1e-3)
                eta = (total - n) / max(rate, 1e-3)
                print(f"[{n}/{total}] {rate:.1f}/s ETA {eta:.0f}s", flush=True)
                P.write_text(json.dumps(d, ensure_ascii=False, indent=2))
            time.sleep(0.12)
    P.write_text(json.dumps(d, ensure_ascii=False, indent=2))
    print(f"[done] {n} covers refetched in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
