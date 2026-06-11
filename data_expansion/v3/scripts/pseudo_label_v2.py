"""
Q4 보강 — 가사 전용 소스 + Q3 best 앙상블 (C Per-Emotion-Weighted) + 라벨별 차등 임계치
=========================================================================================
편향 원인 (Q4 v1):
  - lyric/ 폴더에 영화 리뷰·제품 후기·트윗 등 비가사 텍스트 혼입 → 기쁨 92.5% 편향

조치:
  1. 가사 전용 CSV만 사용 (lyric/code/lyrics.csv, lyric/previous_csv/lyrics_analyzed_final.csv)
  2. 가사 → 문장 분리 (이미 split된 것이 있다면 활용)
  3. Q3 best 앙상블(C Per-Emotion-Weighted) 사용 — paper RQ1 모델 + 라벨 재정렬
  4. 라벨별 차등 임계치 (기쁨은 0.95+, 다른 라벨은 0.7+)
"""

import json
import argparse
import random
import re
import numpy as np
import pandas as pd
from pathlib import Path
from collections import Counter
import torch
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score
from transformers import AutoTokenizer, AutoModelForSequenceClassification

ROOT = Path("/home/hj/research/sw_engineering/B_ml-kg-support-agent")
LYRIC_SOURCES = [
    Path("/home/hj/research/lyric/code/lyrics.csv"),
    Path("/home/hj/research/lyric/previous_csv/lyrics_analyzed_final.csv"),
    Path("/home/hj/research/lyric/wsd_verification/lyrics_preprocessed.csv"),
]
SEED_PATH = ROOT / "data_expansion/v1/seed_6class.jsonl"
OUTPUT_DIR = ROOT / "data_expansion/v3"
MODELS_DIR = Path("/home/hj/research/paper/RQ1/models_singlestage/cond3")
LABEL_NAMES = {0: "분노", 1: "슬픔", 2: "불안", 3: "상처", 4: "당황", 5: "기쁨"}
B_FROM_PAPER = [2, 5, 3, 4, 1, 0]  # paper id 순서 → B label_code 순서
SEEDS = [42, 123, 2024]
MODEL_NAMES = ["klue-bert", "klue-roberta", "kcbert", "koelectra", "deberta-v3"]
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
BATCH_SIZE = 32
MAX_LEN = 256
TAU = 1.0

# 라벨별 차등 임계치 (기쁨이 다수 클래스라 더 엄격하게)
THRESHOLDS = {
    0: 0.70,  # 분노
    1: 0.70,  # 슬픔
    2: 0.70,  # 불안
    3: 0.70,  # 상처
    4: 0.70,  # 당황
    5: 0.95,  # 기쁨 — 다수 클래스 편향 방지
}


def softmax(x, axis=-1):
    e = np.exp(x - np.max(x, axis=axis, keepdims=True))
    return e / e.sum(axis=axis, keepdims=True)


def gather_lyric_sentences(max_n: int, seed: int = 42) -> list:
    """가사 전용 CSV에서만 문장 단위로 수집."""
    sents = []
    for path in LYRIC_SOURCES:
        if not path.exists():
            print(f"  ⚠️ skip: {path}")
            continue
        try:
            df = pd.read_csv(path, encoding="utf-8")
            print(f"  ✓ {path.name}: {len(df)}곡 ({list(df.columns)[:6]})")

            # sentences 컬럼이 있고 list-like면 우선 사용
            if "sentences" in df.columns:
                for x in df["sentences"].dropna():
                    s = str(x)
                    # list-like("['...', '...']") parsing 시도
                    if s.startswith("[") and s.endswith("]"):
                        try:
                            items = eval(s)
                            for it in items:
                                it = str(it).strip()
                                if 5 <= len(it) <= 85:
                                    sents.append(it)
                        except:
                            pass
                    else:
                        for line in s.split("\n"):
                            line = line.strip()
                            if 5 <= len(line) <= 85:
                                sents.append(line)
            elif "lyric" in df.columns or "lyric_clean" in df.columns:
                col = "lyric_clean" if "lyric_clean" in df.columns else "lyric"
                for x in df[col].dropna():
                    s = str(x)
                    # 줄바꿈, 마침표 기준 분할
                    for chunk in re.split(r"[\n\.\!\?]+", s):
                        chunk = chunk.strip()
                        if 5 <= len(chunk) <= 85:
                            sents.append(chunk)
        except Exception as e:
            print(f"  ❌ read error {path}: {e}")

    print(f"\n총 가사 문장 후보: {len(sents)}")
    sents = list(dict.fromkeys(sents))  # dedup
    print(f"중복 제거 후: {len(sents)}")
    random.seed(seed)
    random.shuffle(sents)
    return sents[:max_n]


def load_seed():
    rows = [json.loads(ln) for ln in SEED_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return pd.DataFrame(rows)


def split_seed(df, seed):
    train, temp = train_test_split(df, test_size=0.30, stratify=df["label_code"], random_state=seed)
    val, test = train_test_split(temp, test_size=0.50, stratify=temp["label_code"], random_state=seed)
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


def softmax_probs(model_name: str, texts: list) -> np.ndarray:
    tok = AutoTokenizer.from_pretrained(str(MODELS_DIR / model_name / "best_model"))
    model = AutoModelForSequenceClassification.from_pretrained(str(MODELS_DIR / model_name / "best_model")).to(DEVICE).eval()
    all_p = []
    with torch.no_grad():
        for i in range(0, len(texts), BATCH_SIZE):
            batch = tok(texts[i:i+BATCH_SIZE], padding=True, truncation=True, max_length=MAX_LEN, return_tensors="pt").to(DEVICE)
            logits = model(**batch).logits
            all_p.append(torch.softmax(logits, dim=-1).cpu().numpy())
    del model
    torch.cuda.empty_cache()
    raw = np.concatenate(all_p, axis=0)
    return raw[:, B_FROM_PAPER]  # B 순서 재정렬


def derive_per_emo_weights(seed: int):
    """Seed val set으로 5 PLM × 6 감정 F1 행렬 도출 → softmax 가중치"""
    df = load_seed()
    _, val_df, _ = split_seed(df, seed)
    text_col = "sentence" if "sentence" in val_df.columns else "text"
    val_texts = val_df[text_col].tolist()
    y_val = np.array(val_df["label_code"])

    f1_per_emo = []
    for m in MODEL_NAMES:
        p = softmax_probs(m, val_texts)
        pred = p.argmax(-1)
        f1e = f1_score(y_val, pred, average=None, labels=list(range(6)))
        f1_per_emo.append(f1e)
    f1_per_emo = np.array(f1_per_emo)  # (M, 6)
    return softmax(f1_per_emo / TAU, axis=0)  # (M, 6) — 감정별 모델 가중


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max_lyrics", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. 가사 수집
    print("=== 1. 가사 전용 소스 수집 ===")
    sents = gather_lyric_sentences(args.max_lyrics, args.seed)
    if not sents:
        print("❌ 가사 후보 없음. 종료.")
        return

    # 2. Seed val set으로 가중치 도출
    print(f"\n=== 2. seed={args.seed} val set으로 감정별 가중치 도출 ===")
    weights = derive_per_emo_weights(args.seed)  # (M, 6)
    print(f"가중치 shape: {weights.shape}")
    for i, m in enumerate(MODEL_NAMES):
        print(f"  {m}: {weights[i].round(3).tolist()}")

    # 3. 5 PLM 추론 (가사)
    print(f"\n=== 3. {len(sents)}문장 × 5 PLM 추론 ===")
    all_probs = []
    for m in MODEL_NAMES:
        print(f"  {m} ...", end="", flush=True)
        p = softmax_probs(m, sents)
        all_probs.append(p)
        print(f" {p.shape}")
    stacked = np.stack(all_probs)  # (M, N, 6)

    # 4. C Per-Emotion-Weighted 앙상블
    print("\n=== 4. C Per-Emotion-Weighted 앙상블 ===")
    weighted = stacked * weights[:, None, :]  # (M, N, 6)
    ensemble_probs = weighted.sum(axis=0)     # (N, 6)
    pred = ensemble_probs.argmax(-1)
    conf = ensemble_probs.max(-1)

    # 5. 라벨별 차등 임계치 적용
    print("\n=== 5. 라벨별 차등 임계치 ===")
    for k, v in THRESHOLDS.items():
        print(f"  {LABEL_NAMES[k]}: ≥{v}")

    df = pd.DataFrame({
        "sentence": sents,
        "label_code": pred,
        "label": [LABEL_NAMES[c] for c in pred],
        "confidence": conf,
    })
    df["threshold"] = df["label_code"].map(THRESHOLDS)
    df["accepted"] = df["confidence"] >= df["threshold"]

    accepted = df[df["accepted"]].drop(columns=["threshold", "accepted"]).reset_index(drop=True)

    # 6. 저장
    out_jsonl = OUTPUT_DIR / "pseudo_labeled_v2.jsonl"
    with out_jsonl.open("w", encoding="utf-8") as f:
        for r in accepted.to_dict(orient="records"):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    df.to_csv(OUTPUT_DIR / "pseudo_labeled_v2_all.csv", index=False)

    # 7. 보고서
    label_counts = Counter(accepted["label_code"])
    raw_counts = Counter(df["label_code"])

    md = ["# Q4 보강 — Pseudo-labeling v2 보고서\n"]
    md.append(f"- 가사 전용 소스: {[str(p) for p in LYRIC_SOURCES]}")
    md.append(f"- 후보 가사 문장: {len(sents)}")
    md.append(f"- 앙상블: **C Per-Emotion-Weighted** (Q3 best)")
    md.append(f"- 라벨별 차등 임계치: " + ", ".join(f"{LABEL_NAMES[k]}≥{v}" for k, v in THRESHOLDS.items()))
    md.append(f"- **통과: {len(accepted)} / {len(df)} ({100*len(accepted)/max(len(df),1):.1f}%)**\n")

    md.append("## 라벨별 분포 (예측 vs 통과)\n")
    md.append("| label | 예측 | 통과 | 통과율 | 임계치 |")
    md.append("|---|---:|---:|---:|---:|")
    for k in sorted(LABEL_NAMES):
        r = raw_counts.get(k, 0)
        a = label_counts.get(k, 0)
        rate = 100 * a / r if r > 0 else 0
        md.append(f"| {LABEL_NAMES[k]} | {r} | {a} | {rate:.1f}% | {THRESHOLDS[k]} |")

    md.append("\n## 신뢰도 분포 (전체 예측)\n```")
    bins = np.linspace(0, 1, 11)
    hist, _ = np.histogram(conf, bins=bins)
    for i in range(10):
        md.append(f"  [{bins[i]:.1f},{bins[i+1]:.1f}) {hist[i]:5d} {'█' * (hist[i] // 100)}")
    md.append("```\n")

    md.append("## 통과 샘플 (라벨별 5건)\n")
    for k in sorted(LABEL_NAMES):
        md.append(f"### {LABEL_NAMES[k]}")
        sub = accepted[accepted["label_code"] == k].head(5)
        for _, r in sub.iterrows():
            md.append(f"- ({r['confidence']:.3f}) {r['sentence']}")
        md.append("")

    (OUTPUT_DIR / "q4_v2_pseudo_label_report.md").write_text("\n".join(md), encoding="utf-8")
    print(f"\n저장:\n  - {out_jsonl}\n  - {OUTPUT_DIR / 'q4_v2_pseudo_label_report.md'}")
    print(f"\n통과 라벨별: " + ", ".join(f"{LABEL_NAMES[k]}={label_counts.get(k,0)}" for k in sorted(LABEL_NAMES)))


if __name__ == "__main__":
    main()
