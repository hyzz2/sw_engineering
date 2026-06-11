"""
실데이터(2019-2023, 498곡) 가사 문장별 6감정 추론.
- 입력 : project_topic/lyrics_by_year_1964_2023_with_lyric.csv
- 모델 : paper/RQ1/models_singlestage/cond3/klue-roberta/best_model
- 출력 : data_expansion/v3/inferred_sentences.jsonl
- 라벨 : B 6-class {0:분노 1:슬픔 2:불안 3:상처 4:당황 5:기쁨}
         paper 라벨 → B 라벨 reorder vector = [2, 5, 3, 4, 1, 0]
"""
import json
import re
import sys
import time
from pathlib import Path

import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

CSV_PATH = "/home/hj/research/sw_engineering/project_topic/lyrics_by_year_1964_2023_with_lyric.csv"
MODEL_DIR = "/home/hj/research/paper/RQ1/models_singlestage/cond3/klue-roberta/best_model"
OUT_PATH = Path(__file__).parent / "inferred_sentences.jsonl"
PAPER_TO_B = [2, 5, 3, 4, 1, 0]  # paper idx → B idx
B_LABELS = ["분노", "슬픔", "불안", "상처", "당황", "기쁨"]
B_MOOD_URI = {
    "분노": "mood_anger",
    "슬픔": "mood_sad",
    "불안": "mood_anxiety",
    "상처": "mood_hurt",
    "당황": "mood_embarrassed",
    "기쁨": "mood_joy",
}


def split_sentences(text: str) -> list[str]:
    lines = [l.strip() for l in re.split(r"\n+", str(text)) if l.strip()]
    return [l for l in lines if 2 <= len(l) <= 100]


def main():
    print(f"[load] csv={CSV_PATH}", flush=True)
    df = pd.read_csv(CSV_PATH)
    sub = df[df["year"].between(2019, 2023) & ~df["x_rated"]].dropna(subset=["lyric"]).copy()
    print(f"[filter] 2019-2023 non-x_rated rows: {len(sub)}", flush=True)

    # song_id, sentence_idx, sentence
    rows: list[tuple[int, int, str]] = []
    for _, r in sub.iterrows():
        sents = split_sentences(r["lyric"])
        for idx, s in enumerate(sents):
            rows.append((int(r["id"]), idx, s))
    print(f"[split] total sentences: {len(rows)}", flush=True)

    print(f"[load] model={MODEL_DIR}", flush=True)
    tok = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model.to(device).eval()
    print(f"[device] {device} | n_labels={model.config.num_labels}", flush=True)

    BS = 64
    out_f = OUT_PATH.open("w", encoding="utf-8")
    t0 = time.time()
    n_done = 0
    with torch.no_grad():
        for i in range(0, len(rows), BS):
            batch = rows[i : i + BS]
            texts = [r[2] for r in batch]
            enc = tok(texts, padding=True, truncation=True, max_length=64, return_tensors="pt")
            enc = {k: v.to(device) for k, v in enc.items()}
            logits = model(**enc).logits.softmax(-1).cpu().numpy()
            for (sid, sidx, sent), probs in zip(batch, logits):
                # paper idx → B idx 재정렬
                b_probs = [float(probs[p]) for p in PAPER_TO_B]
                b_idx = max(range(6), key=lambda k: b_probs[k])
                lbl = B_LABELS[b_idx]
                rec = {
                    "song_id": sid,
                    "sentence_idx": sidx,
                    "sentence": sent,
                    "mood_label": lbl,
                    "mood_uri": B_MOOD_URI[lbl],
                    "confidence": round(b_probs[b_idx], 4),
                    "probs": {l: round(p, 4) for l, p in zip(B_LABELS, b_probs)},
                }
                out_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n_done += len(batch)
            if (i // BS) % 20 == 0:
                elapsed = time.time() - t0
                rate = n_done / max(elapsed, 1e-3)
                eta = (len(rows) - n_done) / max(rate, 1e-3)
                print(f"[infer] {n_done}/{len(rows)} | {rate:.0f} sent/s | ETA {eta:.0f}s", flush=True)
    out_f.close()
    print(f"[done] wrote {n_done} sentences → {OUT_PATH} in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    sys.exit(main())
