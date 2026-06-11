"""
Q4 — Pseudo-labeling + 신뢰도 검증
======================================
Q3에서 가장 성능 좋은 앙상블 기법(예: C Per-emotion-Weighted)으로
무라벨 가사를 자동 라벨링 + confidence ≥ THRESHOLD 통과만 채택.

데이터 출처: /home/hj/research/lyric/melon_data/  (read-only, **Spotify 사용 절대 금지**)

실행:
  conda activate sw_eng
  python pseudo_label.py --threshold 0.8 --max_lyrics 5000
"""

import json
import argparse
import random
import numpy as np
import pandas as pd
from pathlib import Path
from collections import Counter
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

ROOT = Path("/home/hj/research/sw_engineering/B_ml-kg-support-agent")
SOURCE_DIR = Path("/home/hj/research/lyric")  # read-only — melon_data는 메타데이터만이라 lyric/ 전체로 확장
OUTPUT_DIR = ROOT / "data_expansion/v3"
MODELS_DIR = Path("/home/hj/research/paper/RQ1/models_singlestage/cond3")  # 실제 학습 가중치 (best_model 하위)
LABEL_NAMES = {0: "분노", 1: "슬픔", 2: "불안", 3: "상처", 4: "당황", 5: "기쁨"}
# paper RQ1 출력 → B 라벨 재정렬 (확률 텐서 컬럼 순서)
B_FROM_PAPER = [2, 5, 3, 4, 1, 0]
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
BATCH_SIZE = 32
MAX_LEN = 256
MODEL_NAMES = ["klue-bert", "klue-roberta", "kcbert", "koelectra", "deberta-v3"]


def softmax(x, axis=-1):
    e = np.exp(x - np.max(x, axis=axis, keepdims=True))
    return e / e.sum(axis=axis, keepdims=True)


def gather_lyrics(max_n: int, seed: int = 42):
    """melon_data 하위에서 한국어 가사 문장 수집 (read-only).
    JSON/CSV/TXT 어느 형식이든 발견 시 흡수.
    """
    sentences = []
    if not SOURCE_DIR.exists():
        print(f"⚠️ 무라벨 소스 없음: {SOURCE_DIR}")
        return sentences

    candidates = []
    for ext in ["*.json", "*.jsonl", "*.csv", "*.tsv", "*.txt"]:
        candidates.extend(SOURCE_DIR.rglob(ext))

    print(f"무라벨 후보 파일 {len(candidates)}개 검색")
    for path in candidates:
        try:
            if path.suffix in {".json", ".jsonl"}:
                txt = path.read_text(encoding="utf-8", errors="ignore")
                if path.suffix == ".jsonl":
                    for line in txt.splitlines():
                        if line.strip():
                            try:
                                d = json.loads(line)
                                lyric = d.get("lyrics") or d.get("lyric") or d.get("text") or d.get("sentence")
                                if isinstance(lyric, str):
                                    for s in lyric.replace("\\n", "\n").split("\n"):
                                        s = s.strip()
                                        if 5 <= len(s) <= 85:
                                            sentences.append(s)
                            except:
                                pass
                else:
                    try:
                        data = json.loads(txt)
                        if isinstance(data, list):
                            for d in data:
                                if isinstance(d, dict):
                                    lyric = d.get("lyrics") or d.get("lyric") or d.get("text") or d.get("sentence")
                                    if isinstance(lyric, str):
                                        for s in lyric.replace("\\n", "\n").split("\n"):
                                            s = s.strip()
                                            if 5 <= len(s) <= 85:
                                                sentences.append(s)
                    except:
                        pass
            elif path.suffix in {".csv", ".tsv"}:
                sep = "\t" if path.suffix == ".tsv" else ","
                try:
                    df = pd.read_csv(path, sep=sep, on_bad_lines="skip", low_memory=False)
                    for col in ["lyrics", "lyric", "lyric_clean", "text", "sentence", "sentences"]:
                        if col in df.columns:
                            for x in df[col].dropna():
                                for s in str(x).split("\n"):
                                    s = s.strip()
                                    if 5 <= len(s) <= 85:
                                        sentences.append(s)
                            break
                except:
                    pass
            elif path.suffix == ".txt":
                txt = path.read_text(encoding="utf-8", errors="ignore")
                for s in txt.split("\n"):
                    s = s.strip()
                    if 5 <= len(s) <= 85:
                        sentences.append(s)
        except Exception as e:
            print(f"  read error: {path}: {e}")

    print(f"수집된 후보 문장: {len(sentences)}")
    sentences = list(dict.fromkeys(sentences))  # dedup, 순서 보존
    print(f"중복 제거 후: {len(sentences)}")
    random.seed(seed)
    random.shuffle(sentences)
    return sentences[:max_n]


def predict_ensemble(texts: list) -> np.ndarray:
    """5 PLM Uniform Soft Voting (Q3 결과로 교체 가능)."""
    all_probs = []
    for model_name in MODEL_NAMES:
        print(f"  추론: {model_name} ({len(texts)}문장)...", end="", flush=True)
        tok = AutoTokenizer.from_pretrained(str(MODELS_DIR / model_name / "best_model"))
        model = AutoModelForSequenceClassification.from_pretrained(str(MODELS_DIR / model_name / "best_model")).to(DEVICE).eval()
        probs = []
        with torch.no_grad():
            for i in range(0, len(texts), BATCH_SIZE):
                batch = tok(texts[i:i+BATCH_SIZE], padding=True, truncation=True, max_length=MAX_LEN, return_tensors="pt").to(DEVICE)
                logits = model(**batch).logits
                probs.append(torch.softmax(logits, dim=-1).cpu().numpy())
        raw = np.concatenate(probs, axis=0)
        all_probs.append(raw[:, B_FROM_PAPER])  # paper → B 재정렬
        del model
        torch.cuda.empty_cache()
        print("OK")
    return np.mean(all_probs, axis=0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--threshold", type=float, default=0.8)
    parser.add_argument("--max_lyrics", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sents = gather_lyrics(args.max_lyrics, args.seed)
    if not sents:
        print("❌ 무라벨 데이터 없음. 종료.")
        return

    print(f"\n앙상블 추론 시작 ({len(sents)}문장 × 5 PLM)...")
    probs = predict_ensemble(sents)  # (N, 6)
    pred = probs.argmax(-1)
    conf = probs.max(-1)

    df = pd.DataFrame({"sentence": sents, "label_code": pred, "label": [LABEL_NAMES[c] for c in pred], "confidence": conf})
    accepted = df[df["confidence"] >= args.threshold].reset_index(drop=True)
    rejected = df[df["confidence"] < args.threshold].reset_index(drop=True)

    out_jsonl = OUTPUT_DIR / "pseudo_labeled.jsonl"
    accepted_records = accepted.to_dict(orient="records")
    with out_jsonl.open("w", encoding="utf-8") as f:
        for r in accepted_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    df.to_csv(OUTPUT_DIR / "pseudo_labeled_all.csv", index=False)

    # 신뢰도 분포 (텍스트 히스토그램)
    bins = np.linspace(0.0, 1.0, 11)
    hist, _ = np.histogram(conf, bins=bins)
    hist_lines = [f"  [{bins[i]:.1f},{bins[i+1]:.1f}) {hist[i]:5d} {'█' * (hist[i] // 50)}" for i in range(len(hist))]

    label_counts = Counter(accepted["label_code"])

    md = ["# Q4 Pseudo-labeling + 신뢰도 검증 보고서\n"]
    md.append(f"- 무라벨 소스: `{SOURCE_DIR}` (read-only)")
    md.append(f"- 후보 문장: {len(sents)}")
    md.append(f"- 앙상블: Uniform Soft Voting (5 PLM, Q3 후 교체 가능)")
    md.append(f"- 신뢰도 임계치: {args.threshold}")
    md.append(f"- **통과: {len(accepted)} / {len(df)} ({100*len(accepted)/max(len(df),1):.1f}%)**\n")

    md.append("## 라벨별 통과 분포\n")
    md.append("| label_code | 라벨 | 통과 건수 |")
    md.append("|---:|---|---:|")
    for k in sorted(LABEL_NAMES):
        md.append(f"| {k} | {LABEL_NAMES[k]} | {label_counts.get(k, 0)} |")

    md.append("\n## 신뢰도 분포 (전체)\n")
    md.append("```")
    md.extend(hist_lines)
    md.append("```\n")

    md.append("## 통과 샘플 (라벨별 5건)\n")
    for k in sorted(LABEL_NAMES):
        md.append(f"### {LABEL_NAMES[k]}")
        sub = accepted[accepted["label_code"] == k].head(5)
        for _, r in sub.iterrows():
            md.append(f"- ({r['confidence']:.3f}) {r['sentence']}")
        md.append("")

    (OUTPUT_DIR / "q4_pseudo_label_report.md").write_text("\n".join(md), encoding="utf-8")
    print(f"\n저장:\n  - {out_jsonl}\n  - {OUTPUT_DIR / 'q4_pseudo_label_report.md'}")


if __name__ == "__main__":
    main()
