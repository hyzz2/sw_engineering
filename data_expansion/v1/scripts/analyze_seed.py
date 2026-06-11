"""
analyze_seed.py — 시드 데이터 통계 분석
원본: /home/hj/research/lyrics_sentence_emotion.jsonl (read-only)
산출: data_expansion/v1/stats.json
"""

import json
import os
import statistics
from collections import defaultdict, Counter

SEED_PATH = "/home/hj/research/lyrics_sentence_emotion.jsonl"
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STATS_PATH = os.path.join(OUT_DIR, "stats.json")

# ── 1. 데이터 읽기 ──────────────────────────────────────────────
records = []
with open(SEED_PATH, "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if line:
            records.append(json.loads(line))

total = len(records)

# ── 2. 라벨 분포 ────────────────────────────────────────────────
label_counts = Counter(r["label"] for r in records)
label_codes = {}
for r in records:
    label_codes[r["label"]] = r.get("label_code", None)

labels_sorted = sorted(label_counts.items(), key=lambda x: -x[1])

label_dist = {}
for label, cnt in labels_sorted:
    label_dist[label] = {
        "count": cnt,
        "pct": round(cnt / total * 100, 2),
        "label_code": label_codes.get(label),
    }

# ── 3. 문장 길이 통계 (글자 단위) ───────────────────────────────
char_lens = [len(r["text"]) for r in records]

def simple_tokenize(text):
    """공백 기준 토큰 분리 (간단 근사)"""
    return text.split()

token_lens = [len(simple_tokenize(r["text"])) for r in records]

def stats_dict(vals):
    return {
        "mean": round(statistics.mean(vals), 2),
        "median": round(statistics.median(vals), 2),
        "min": min(vals),
        "max": max(vals),
        "stdev": round(statistics.stdev(vals), 2) if len(vals) > 1 else 0,
    }

char_stats = stats_dict(char_lens)
token_stats = stats_dict(token_lens)

# ── 4. 라벨별 샘플 5개 ──────────────────────────────────────────
label_samples = defaultdict(list)
for r in records:
    if len(label_samples[r["label"]]) < 5:
        label_samples[r["label"]].append(r["text"])

# ── 5. 출처/연도/아티스트 메타 ──────────────────────────────────
sources = Counter(r["metadata"].get("source", "unknown") for r in records)
years = [r["metadata"].get("year") for r in records if r["metadata"].get("year")]
year_dist = Counter(years)

singers = Counter(r["metadata"].get("singer", "") for r in records if r["metadata"].get("singer"))
top_singers = dict(singers.most_common(10))

# ── 6. 클래스 불균형 지수 ───────────────────────────────────────
counts = list(label_counts.values())
imbalance_ratio = round(max(counts) / min(counts), 2)  # 최다/최소 비율

# ── 7. stats.json 저장 ──────────────────────────────────────────
stats = {
    "total_sentences": total,
    "num_labels": len(label_counts),
    "label_distribution": label_dist,
    "samples_per_label": {k: v for k, v in label_samples.items()},
    "sentence_length_chars": char_stats,
    "sentence_length_tokens": token_stats,
    "source_distribution": dict(sources),
    "year_distribution": {str(k): v for k, v in sorted(year_dist.items())},
    "top_singers": top_singers,
    "imbalance_ratio_max_min": imbalance_ratio,
}

with open(STATS_PATH, "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

print(f"[OK] stats.json 저장 완료: {STATS_PATH}")
print(f"     총 문장: {total}")
print(f"     라벨 수: {len(label_counts)}")
for label, cnt in labels_sorted:
    print(f"     {label:8s}: {cnt:5d}건 ({cnt/total*100:.1f}%)")
print(f"     문장 평균 길이(글자): {char_stats['mean']}")
print(f"     문장 평균 길이(토큰): {token_stats['mean']}")
print(f"     클래스 불균형 비율(최다/최소): {imbalance_ratio}")
