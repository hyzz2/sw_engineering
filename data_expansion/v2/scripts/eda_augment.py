"""
Q1 — Korean EDA (Easy Data Augmentation) for Lyric Sentence Emotion
====================================================================
Wei & Zou (2019) 4가지 기법 (SR, RI, RS, RD)을 한국어 가사 문장에 적용.
- 입력: data_expansion/v1/seed_6class.jsonl (3,431문장, 6라벨)
- 출력: data_expansion/v2/seed_eda_expanded.jsonl
- 라벨 보존, 클래스 균형 (적은 라벨 → 많은 증강)

실행:
  conda activate sw_eng
  python eda_augment.py --num_aug 4 --alpha 0.1
"""

import json
import argparse
import random
from pathlib import Path
from collections import Counter

# koeda 한국어 EDA
from koeda import EDA

LABEL_NAMES = {0: "분노", 1: "슬픔", 2: "불안", 3: "상처", 4: "당황", 5: "기쁨"}

ROOT = Path("/home/hj/research/sw_engineering/B_ml-kg-support-agent")
INPUT_PATH = ROOT / "data_expansion/v1/seed_6class.jsonl"
OUTPUT_DIR = ROOT / "data_expansion/v2"
OUTPUT_PATH = OUTPUT_DIR / "seed_eda_expanded.jsonl"
REPORT_PATH = OUTPUT_DIR / "q1_eda_report.md"


def load_jsonl(path: Path) -> list:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def class_balance_factor(label_counts: dict, max_aug: int = 5) -> dict:
    """소수 라벨일수록 많이 증강 — 1~max_aug 사이"""
    max_count = max(label_counts.values())
    factors = {}
    for label, count in label_counts.items():
        ratio = max_count / count
        factors[label] = min(max_aug, max(1, round(ratio)))
    return factors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--num_aug", type=int, default=4, help="기본 증강 수 (라벨별 추가 가중)")
    parser.add_argument("--alpha", type=float, default=0.1, help="EDA alpha (변형 비율)")
    parser.add_argument("--max_aug", type=int, default=5, help="라벨 균형 최대 배수")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)

    eda = EDA(
        morpheme_analyzer="Okt",
        alpha_sr=args.alpha,
        alpha_ri=args.alpha,
        alpha_rs=args.alpha,
        prob_rd=args.alpha,
    )

    rows = load_jsonl(INPUT_PATH)
    print(f"입력: {len(rows)}문장 ({INPUT_PATH})")

    label_counts = Counter(r.get("label_code", r.get("label")) for r in rows)
    print("라벨별 분포 (원본):")
    for k in sorted(label_counts):
        print(f"  {k} {LABEL_NAMES[k]}: {label_counts[k]}")

    factors = class_balance_factor(label_counts, max_aug=args.max_aug)
    print("라벨별 증강 배수:")
    for k in sorted(factors):
        print(f"  {k} {LABEL_NAMES[k]}: x{factors[k]}")

    augmented = []
    text_field = "sentence"
    if rows and "sentence" not in rows[0]:
        text_field = "text"

    for idx, r in enumerate(rows):
        text = r[text_field]
        label = r.get("label_code", r.get("label"))
        # 원본 보존
        augmented.append({**r, "_aug": "original", "_orig_idx": idx})

        n = factors[label] * args.num_aug
        try:
            aug_texts = eda(text, p=(args.alpha, args.alpha, args.alpha, args.alpha), repetition=n)
            if isinstance(aug_texts, str):
                aug_texts = [aug_texts]
            for j, t in enumerate(aug_texts):
                if t and t != text:
                    new = dict(r)
                    new[text_field] = t
                    new["_aug"] = f"eda_{j}"
                    new["_orig_idx"] = idx
                    augmented.append(new)
        except Exception as e:
            print(f"  ⚠️ idx={idx} EDA 실패: {e}")

        if (idx + 1) % 200 == 0:
            print(f"  진행: {idx+1}/{len(rows)} → 누적 {len(augmented)}")

    write_jsonl(OUTPUT_PATH, augmented)
    print(f"출력: {len(augmented)}문장 → {OUTPUT_PATH}")

    aug_label_counts = Counter(r.get("label_code", r.get("label")) for r in augmented)

    report_md = []
    report_md.append("# Q1 EDA 데이터 증강 보고서\n")
    report_md.append(f"- 입력: `{INPUT_PATH.name}` ({len(rows)}문장)")
    report_md.append(f"- 출력: `{OUTPUT_PATH.name}` ({len(augmented)}문장)")
    report_md.append(f"- 증강 배수 평균: {len(augmented)/len(rows):.2f}배")
    report_md.append(f"- EDA alpha: {args.alpha}, max_aug: {args.max_aug}, num_aug: {args.num_aug}\n")
    report_md.append("## 라벨별 분포 변화\n")
    report_md.append("| 라벨 | 원본 | 증강 후 | 증가율 | 증강 배수 |")
    report_md.append("|---|---:|---:|---:|---:|")
    for k in sorted(label_counts):
        orig = label_counts[k]
        new = aug_label_counts.get(k, 0)
        ratio = (new - orig) / orig * 100
        report_md.append(f"| {k} {LABEL_NAMES[k]} | {orig} | {new} | +{ratio:.1f}% | x{factors[k]} |")
    report_md.append(f"| **합계** | **{sum(label_counts.values())}** | **{sum(aug_label_counts.values())}** | — | — |")
    report_md.append("\n## 샘플 증강 예시 (라벨별 3개)\n")
    for k in sorted(label_counts):
        report_md.append(f"### {LABEL_NAMES[k]} (label_code={k})")
        samples = [r for r in augmented if r.get("label_code", r.get("label")) == k][:3]
        for s in samples:
            report_md.append(f"- ({s.get('_aug', 'orig')}) {s[text_field]}")
        report_md.append("")
    REPORT_PATH.write_text("\n".join(report_md), encoding="utf-8")
    print(f"보고서 저장: {REPORT_PATH}")


if __name__ == "__main__":
    main()
