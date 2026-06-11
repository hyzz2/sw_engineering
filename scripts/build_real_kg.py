"""
실데이터 KG 빌드: 2019~2023 498곡 + 26,792 LyricSentence + Artist + Mood 집계.
출력 TTL → ontology/real_data_2019_2023.ttl (Fuseki 로드용)
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

CSV = "/home/hj/research/sw_engineering/project_topic/lyrics_by_year_1964_2023_with_lyric.csv"
INFER = "/home/hj/research/sw_engineering/B_ml-kg-support-agent/data_expansion/v3/inferred_sentences.jsonl"
OUT_TTL = Path("/home/hj/research/sw_engineering/A_kg-agent/ontology/real_data_2019_2023.ttl")

MOOD_LABELS = {
    "mood_anger": "분노",
    "mood_sad": "슬픔",
    "mood_anxiety": "불안",
    "mood_hurt": "상처",
    "mood_embarrassed": "당황",
    "mood_joy": "기쁨",
}


def slug(s: str) -> str:
    """아티스트/제목 → URI 슬러그(영문/숫자 + 한글 그대로)."""
    s = re.sub(r"\s+", "_", str(s).strip())
    s = re.sub(r"[^\w가-힣ㄱ-ㅎㅏ-ㅣ]", "", s)
    return s or "unknown"


def ttl_str(s: str) -> str:
    """TTL 문자열 리터럴 이스케이프."""
    return str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "")


def main():
    print("[load] csv + infer", flush=True)
    df = pd.read_csv(CSV)
    sub = df[df["year"].between(2019, 2023) & ~df["x_rated"]].dropna(subset=["lyric"])
    sub = sub.drop_duplicates(subset=["id"], keep="first").copy()
    print(f"[csv] {len(sub)} unique songs", flush=True)

    # 추론 결과 → song_id별 문장 리스트
    by_song_map: dict[int, dict[int, dict]] = defaultdict(dict)  # song_id → {sentence_idx → rec} (dedup)
    with open(INFER, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            by_song_map[r["song_id"]][r["sentence_idx"]] = r
    by_song: dict[int, list[dict]] = {sid: sorted(d.values(), key=lambda x: x["sentence_idx"]) for sid, d in by_song_map.items()}
    print(f"[infer] {sum(len(v) for v in by_song.values())} unique sentences for {len(by_song)} songs", flush=True)

    # 아티스트 unique → slug 매핑
    artists = sorted(set(sub["artist"].astype(str)))
    art_slug: dict[str, str] = {}
    used = Counter()
    for a in artists:
        s = slug(a)
        used[s] += 1
        art_slug[a] = s if used[s] == 1 else f"{s}_{used[s]}"

    out = OUT_TTL.open("w", encoding="utf-8")
    out.write(
        "@prefix ms:   <http://music-search.org/ontology#> .\n"
        "@prefix msd:  <http://music-search.org/data/> .\n"
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
        "@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .\n"
        "@prefix owl:  <http://www.w3.org/2002/07/owl#> .\n\n"
        "# Moodia 실데이터 KG (2019~2023, 498곡, 26,792 가사 문장)\n"
        "# 생성: build_real_kg.py / B klue-roberta 6감정 추론 결과 결합\n\n"
    )

    # ── Mood 인스턴스 ──────────────────────────────────────────────────────
    out.write("# ── Mood 인스턴스 ──\n")
    for uri, label in MOOD_LABELS.items():
        out.write(f'msd:{uri} a ms:Mood ; rdfs:label "{label}"@ko .\n')
    out.write("\n")

    # ── Era ───────────────────────────────────────────────────────────────
    out.write("# ── Era ──\n")
    out.write('msd:era_2020s a ms:Era ; rdfs:label "2020년대"@ko .\n')
    out.write('msd:era_2010s a ms:Era ; rdfs:label "2010년대"@ko .\n\n')

    # ── Artist ────────────────────────────────────────────────────────────
    out.write("# ── Artist ──\n")
    for name, sl in art_slug.items():
        out.write(
            f'msd:artist_{sl} a ms:Artist ; '
            f'rdfs:label "{ttl_str(name)}"@ko ; '
            f'ms:artistName "{ttl_str(name)}" .\n'
        )
    out.write("\n")

    # ── Song + LyricSentence ──────────────────────────────────────────────
    out.write("# ── Song + LyricSentence ──\n")
    n_song = 0
    n_sent = 0
    for _, r in sub.iterrows():
        sid = int(r["id"])
        title = str(r["title"])
        year = int(r["year"])
        artist = str(r["artist"])
        lyric_full = str(r["lyric"])

        # 곡-레벨 집계 무드 (문장별 mood majority)
        sentences = by_song.get(sid, [])
        agg_counter: Counter = Counter()
        for s in sentences:
            agg_counter[s["mood_uri"]] += 1
        # ms:hasMood = top1, top2 (있으면)
        top_moods = [m for m, _ in agg_counter.most_common(1)]  # dominant만 (search 일관성)
        era = "msd:era_2020s" if year >= 2020 else "msd:era_2010s"

        out.write(
            f"\nmsd:song_{sid} a ms:Song ;\n"
            f'    rdfs:label "{ttl_str(title)}"@ko ;\n'
            f'    ms:title "{ttl_str(title)}" ;\n'
            f'    ms:releasedDate "{year}-01-01"^^xsd:date ;\n'
            f'    ms:lyrics "{ttl_str(lyric_full)}" ;\n'
            f"    ms:performedBy msd:artist_{art_slug[artist]} ;\n"
            f"    ms:hasEra {era}"
        )
        for m in top_moods:
            out.write(f" ;\n    ms:hasMood msd:{m}")
        out.write(" .\n")
        n_song += 1

        # LyricSentence
        for s in sentences:
            ls_uri = f"msd:ls_{sid}_{s['sentence_idx']}"
            out.write(
                f"{ls_uri} a ms:LyricSentence ;\n"
                f'    rdfs:label "{ttl_str(s["sentence"])}" ;\n'
                f"    ms:partOf msd:song_{sid} ;\n"
                f'    ms:sentenceIndex {s["sentence_idx"]} ;\n'
                f"    ms:hasMood msd:{s['mood_uri']} ;\n"
                f'    ms:taggingConfidence "{s["confidence"]}"^^xsd:decimal .\n'
            )
            n_sent += 1

    out.close()
    print(f"[ttl] wrote {n_song} songs + {n_sent} sentences → {OUT_TTL}", flush=True)
    print(f"[size] {OUT_TTL.stat().st_size / 1024:.1f} KB", flush=True)


if __name__ == "__main__":
    main()
