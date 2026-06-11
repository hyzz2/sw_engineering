"""
LyricsTheme fallback 보강 — 미매칭 가사에서 빈출 단어 분석 → 키워드 사전 v1.1
"""
import json
import re
from collections import Counter
from pathlib import Path
from konlpy.tag import Okt

ROOT = Path("/home/hj/research/sw_engineering")
TAGGED = ROOT / "A_kg-agent/ontology/lyrics_theme_tagged.jsonl"
LEXICON_PATH = ROOT / "A_kg-agent/ontology/lyrics_theme_lexicon.json"

okt = Okt()
STOPWORDS = {"이", "그", "저", "것", "수", "거", "내", "넌", "난", "너", "나", "우리", "있", "없", "되", "하", "안", "더", "다", "또", "그래", "그냥", "지금", "정말", "다시", "이제"}


def main():
    rows = [json.loads(ln) for ln in TAGGED.read_text(encoding="utf-8").splitlines() if ln.strip()]
    fallback = [r for r in rows if r["lyrics_theme_key"] == "fallback"]
    print(f"Fallback sentences: {len(fallback)} / {len(rows)}")

    # 명사 + 형용사 추출
    noun_counter = Counter()
    adj_counter = Counter()
    for r in fallback:
        s = r["sentence"]
        try:
            for word, pos in okt.pos(s, norm=True, stem=True):
                if len(word) < 2 or word in STOPWORDS:
                    continue
                if pos == "Noun":
                    noun_counter[word] += 1
                elif pos in ("Adjective", "Verb"):
                    adj_counter[word] += 1
        except Exception:
            continue

    print("\n=== Top 40 명사 ===")
    for w, c in noun_counter.most_common(40):
        print(f"  {w:>10} : {c}")
    print("\n=== Top 30 형용사/동사 (어간) ===")
    for w, c in adj_counter.most_common(30):
        print(f"  {w:>10} : {c}")

    # 새 카테고리 키워드 후보 자동 매핑
    add_to = {
        "love": [],
        "breakup": [],
        "nostalgia": [],
        "comfort": [],
        "hope_dream": [],
        "youth_party": [],
        "freedom": [],
        "season": [],
        "nature": [],
        "daily_life": [],
        # 신규 후보
        "body_emotion": [],
        "longing": [],
    }
    suggestions = {}
    for w, c in noun_counter.most_common(80):
        if c < 3:
            continue
        # 단순 룰 매핑
        if any(k in w for k in ["마음", "심장", "눈물", "가슴", "숨"]):
            add_to.setdefault("body_emotion", []).append(w)
        elif any(k in w for k in ["기억", "추억", "그리움"]):
            add_to["nostalgia"].append(w)
        elif any(k in w for k in ["오늘", "내일", "어제", "밤", "낮", "아침", "저녁"]):
            add_to["daily_life"].append(w)
        elif any(k in w for k in ["하늘", "별", "달", "바다", "구름"]):
            add_to["nature"].append(w)
        elif any(k in w for k in ["사랑", "그대", "당신", "자기"]):
            add_to["love"].append(w)
        elif any(k in w for k in ["꿈", "희망", "미래"]):
            add_to["hope_dream"].append(w)
        elif any(k in w for k in ["함께", "친구", "우리"]):
            add_to["daily_life"].append(w)
        else:
            suggestions[w] = c

    print("\n=== 카테고리별 추가 키워드 제안 ===")
    for k, ws in add_to.items():
        if ws:
            print(f"  {k}: {ws}")
    print("\n=== 미분류 빈출 명사 (수동 검토 후보) ===")
    for w, c in sorted(suggestions.items(), key=lambda x: -x[1])[:20]:
        print(f"  {w}: {c}")

    # lexicon 보강 (자동 적용)
    lex = json.loads(LEXICON_PATH.read_text(encoding="utf-8"))
    if "body_emotion" in add_to and add_to["body_emotion"]:
        lex["themes"]["body_emotion"] = {
            "uri": "msd:theme_body_emotion",
            "label_ko": "감정표현(신체)",
            "label_en": "Body/Emotion Expression",
            "keywords": list(set(add_to["body_emotion"] + ["마음", "심장", "눈물", "가슴", "숨", "눈빛", "손"])),
        }
        if "body_emotion" not in lex["priority_order"]:
            lex["priority_order"].insert(3, "body_emotion")

    # 기존 카테고리에 키워드 추가 (중복 제거)
    for cat, words in add_to.items():
        if cat in lex["themes"] and words:
            existing = set(lex["themes"][cat]["keywords"])
            existing.update(words)
            lex["themes"][cat]["keywords"] = sorted(existing)

    # 자주 나오는 longing/감정 단어 추가
    longing_keywords = ["기다리", "그리워", "보고싶", "사라지", "지나가", "이루어"]
    if "longing" not in lex["themes"]:
        lex["themes"]["longing"] = {
            "uri": "msd:theme_longing",
            "label_ko": "그리움/기다림",
            "label_en": "Longing/Waiting",
            "keywords": longing_keywords + ["멀어", "떠난", "기다림", "기다려"],
        }
        if "longing" not in lex["priority_order"]:
            lex["priority_order"].insert(2, "longing")

    lex["version"] = "1.1.0"
    LEXICON_PATH.write_text(json.dumps(lex, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n✅ lexicon v1.1.0 업데이트 → {LEXICON_PATH}")
    print(f"   총 카테고리: {len(lex['themes'])}")


if __name__ == "__main__":
    main()
