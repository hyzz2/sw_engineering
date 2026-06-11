"""
LyricsTheme 키워드 분류기 (Mood 매핑 옵션 (e) 자동 태깅용)
========================================================
사용:
  python lyrics_theme_classifier.py --in <jsonl> --out <jsonl>
  jsonl 각 행에 'sentence' 필드가 있어야 함. 출력에 'lyrics_theme', 'theme_uri', 'theme_score' 추가.
"""
import json
import argparse
from pathlib import Path

LEXICON_PATH = Path(__file__).parent / "lyrics_theme_lexicon.json"


def load_lexicon():
    return json.loads(LEXICON_PATH.read_text(encoding="utf-8"))


def classify(text: str, lex: dict) -> tuple[str, str, int]:
    """반환: (theme_key, theme_uri, score). 점수가 minimum_score 미만이면 fallback."""
    scores = {}
    for key, theme in lex["themes"].items():
        score = sum(1 for kw in theme["keywords"] if kw in text)
        if score > 0:
            scores[key] = score

    if not scores or max(scores.values()) < lex["minimum_score"]:
        return ("fallback", lex["fallback_theme"], 0)

    max_score = max(scores.values())
    candidates = [k for k, s in scores.items() if s == max_score]
    # 동점 시 priority_order 따름
    for k in lex["priority_order"]:
        if k in candidates:
            return (k, lex["themes"][k]["uri"], max_score)
    # priority_order에 없는 경우 첫 번째
    k = candidates[0]
    return (k, lex["themes"][k]["uri"], max_score)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="input_path", required=True)
    p.add_argument("--out", dest="output_path", required=True)
    args = p.parse_args()

    lex = load_lexicon()

    rows_in = [json.loads(ln) for ln in Path(args.input_path).read_text(encoding="utf-8").splitlines() if ln.strip()]
    rows_out = []
    counts = {}
    for r in rows_in:
        text = r.get("sentence") or r.get("text") or ""
        key, uri, score = classify(text, lex)
        out = dict(r)
        out["lyrics_theme_key"] = key
        out["lyrics_theme_uri"] = uri
        out["lyrics_theme_score"] = score
        rows_out.append(out)
        counts[key] = counts.get(key, 0) + 1

    Path(args.output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output_path, "w", encoding="utf-8") as f:
        for r in rows_out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"입력: {len(rows_in)}건 → 출력: {len(rows_out)}건")
    print("테마별 분포:")
    for k in sorted(counts, key=lambda x: -counts[x]):
        print(f"  {k}: {counts[k]}")


if __name__ == "__main__":
    main()
