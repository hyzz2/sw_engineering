"""
자동 태깅 → KG 트리플 변환기 (Mood + LyricsTheme)
====================================================
입력:
  - B Q4 v2 결과: pseudo_labeled_v2.jsonl (sentence + label_code + confidence)
  - LyricsTheme 분류 결과: lyrics_theme_tagged.jsonl (sentence + lyrics_theme_uri)

출력:
  - Turtle: A_kg-agent/ontology/auto_tagged_v0.ttl
  - sentence URI: msd:sentence_<sha8>
  - 트리플:
      msd:sentence_xxx a ms:LyricSentence ;
          rdfs:label "..." ;
          ms:hasMood msd:mood_xxx ;
          ms:hasLyricsTheme msd:theme_xxx ;
          ms:taggingConfidence "0.92"^^xsd:float ;
          ms:taggingMethod "B-ensemble-C + theme-lexicon-v1" .

이후 Fuseki에 HTTP POST로 적재.
"""

import json
import hashlib
from pathlib import Path

ROOT = Path("/home/hj/research/sw_engineering")
B_OUT = ROOT / "B_ml-kg-support-agent/data_expansion/v3/pseudo_labeled_v2.jsonl"
THEME_OUT = ROOT / "A_kg-agent/ontology/lyrics_theme_tagged.jsonl"
OUT_TTL = ROOT / "A_kg-agent/ontology/auto_tagged_v0.ttl"

# B label_code → ms:Mood 인스턴스 URI
MOOD_URI = {
    0: "msd:mood_anger",
    1: "msd:mood_sadness",
    2: "msd:mood_anxiety",
    3: "msd:mood_hurt",
    4: "msd:mood_embarrassment",
    5: "msd:mood_joy",
}


def sha8(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]


def escape_ttl(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def main():
    # B Q4 v2 + theme 결과 로드 (theme이 우월 — 같은 sentence 기준으로 join)
    b_rows = [json.loads(ln) for ln in B_OUT.read_text(encoding="utf-8").splitlines() if ln.strip()]
    theme_rows = {r["sentence"]: r for r in (json.loads(ln) for ln in THEME_OUT.read_text(encoding="utf-8").splitlines() if ln.strip())}

    print(f"B Q4 v2: {len(b_rows)}건")
    print(f"Theme tagged: {len(theme_rows)}건")

    lines = [
        "@prefix ms:   <http://music-search.org/ontology#> .",
        "@prefix msd:  <http://music-search.org/data/> .",
        "@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
        "@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .",
        "",
        "# ===========================================",
        "# 자동 태깅 결과 v0 (Mood + LyricsTheme)",
        "# 출처: B Q4 v2 (C 앙상블, 차등 임계치) + LyricsTheme keyword classifier",
        "# 생성일: 2026-05-09",
        "# ===========================================",
        "",
        "msd:auto_tag_method_v0 a ms:TaggingMethod ;",
        "    rdfs:label \"B C-ensemble + theme-lexicon v1.0\"@en ;",
        "    rdfs:comment \"5 PLM Per-Emotion-Weighted ensemble for Mood + keyword lexicon for LyricsTheme.\"@en .",
        "",
    ]

    n_emit = 0
    for b in b_rows:
        sent = b["sentence"]
        sha = sha8(sent)
        sent_uri = f"msd:sentence_{sha}"
        mood_uri = MOOD_URI.get(int(b["label_code"]))
        if not mood_uri:
            continue
        confidence = b.get("confidence", 0.0)
        theme = theme_rows.get(sent, {})
        theme_uri = theme.get("lyrics_theme_uri", "msd:theme_daily")

        block = [
            f"{sent_uri} a ms:LyricSentence ;",
            f'    rdfs:label "{escape_ttl(sent)}"@ko ;',
            f"    ms:hasMood {mood_uri} ;",
            f"    ms:hasLyricsTheme {theme_uri} ;",
            f'    ms:taggingConfidence "{confidence:.4f}"^^xsd:float ;',
            f"    ms:taggedBy msd:auto_tag_method_v0 .",
            "",
        ]
        lines.extend(block)
        n_emit += 1

    OUT_TTL.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n생성: {n_emit} sentence 트리플 → {OUT_TTL}")
    print(f"파일 크기: {OUT_TTL.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
