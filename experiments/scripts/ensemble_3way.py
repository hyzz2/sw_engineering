"""
Q3 — 앙상블 3종 기법 비교 (RQ1 영감 기반)
==============================================
기존 5 PLM 체크포인트로 시드 데이터에서 softmax probability 수집 → 앙상블 3종 비교:

  A. Uniform Soft Voting       — w_m = 1/M (균등)
  B. Model-level Weighted      — w_m = softmax(F1_m / τ)  (검증세트 F1)
  C. Per-emotion Weighted      — w_{m,e} = softmax(F1_{m,e} / τ)  (감정별 차등)

다중 시드(42, 123, 2024) 평균 ± std 보고. McNemar's test 비교.

실행:
  conda activate sw_eng
  python ensemble_3way.py
"""

import json
import argparse
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, classification_report
from statsmodels.stats.contingency_tables import mcnemar
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

ROOT = Path("/home/hj/research/sw_engineering/B_ml-kg-support-agent")
DATA_PATH = ROOT / "data_expansion/v1/seed_6class.jsonl"
MODELS_DIR = Path("/home/hj/research/paper/RQ1/models_singlestage/cond3")  # 실제 학습 가중치 (best_model 하위)
OUTPUT_DIR = ROOT / "experiments/ensemble_results"
LABEL_NAMES = {0: "분노", 1: "슬픔", 2: "불안", 3: "상처", 4: "당황", 5: "기쁨"}
# paper RQ1 출력 → B 라벨 재정렬 (probability 텐서 컬럼 순서를 B와 일치시킴)
# paper: 0=기쁨, 1=당황, 2=분노, 3=불안, 4=상처, 5=슬픔
# B 0=분노 → paper 2; B 1=슬픔 → paper 5; B 2=불안 → paper 3
# B 3=상처 → paper 4; B 4=당황 → paper 1; B 5=기쁨 → paper 0
B_FROM_PAPER = [2, 5, 3, 4, 1, 0]
SEEDS = [42, 123, 2024]
MODEL_NAMES = ["klue-bert", "klue-roberta", "kcbert", "koelectra", "deberta-v3"]
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
BATCH_SIZE = 32
MAX_LEN = 256
TAU = 1.0  # softmax temperature for weight derivation


def load_data() -> pd.DataFrame:
    rows = [json.loads(ln) for ln in DATA_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return pd.DataFrame(rows)


def split(df: pd.DataFrame, seed: int):
    train, temp = train_test_split(df, test_size=0.30, stratify=df["label_code"], random_state=seed)
    val, test = train_test_split(temp, test_size=0.50, stratify=temp["label_code"], random_state=seed)
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


def softmax_probs(model_name: str, df: pd.DataFrame) -> np.ndarray:
    """반환: (N, 6) softmax probabilities"""
    tok = AutoTokenizer.from_pretrained(str(MODELS_DIR / model_name / "best_model"))
    model = AutoModelForSequenceClassification.from_pretrained(str(MODELS_DIR / model_name / "best_model")).to(DEVICE).eval()
    text_col = "sentence" if "sentence" in df.columns else "text"
    texts = df[text_col].tolist()
    all_probs = []
    with torch.no_grad():
        for i in range(0, len(texts), BATCH_SIZE):
            batch = tok(texts[i:i+BATCH_SIZE], padding=True, truncation=True, max_length=MAX_LEN, return_tensors="pt").to(DEVICE)
            logits = model(**batch).logits
            all_probs.append(torch.softmax(logits, dim=-1).cpu().numpy())
    del model
    torch.cuda.empty_cache()
    raw = np.concatenate(all_probs, axis=0)
    # paper 라벨 순서 → B 라벨 순서로 재정렬
    return raw[:, B_FROM_PAPER]


def softmax(x, axis=-1):
    e = np.exp(x - np.max(x, axis=axis, keepdims=True))
    return e / e.sum(axis=axis, keepdims=True)


def technique_A_uniform(probs_list: list) -> np.ndarray:
    """w_m = 1/M"""
    M = len(probs_list)
    return np.mean(probs_list, axis=0)


def technique_B_model_weighted(probs_list: list, val_f1: np.ndarray) -> np.ndarray:
    """w_m = softmax(F1_m / τ)"""
    weights = softmax(val_f1 / TAU)
    return np.tensordot(weights, np.stack(probs_list), axes=([0], [0]))


def technique_C_per_emotion(probs_list: list, val_f1_per_emo: np.ndarray) -> np.ndarray:
    """w_{m,e} = softmax(F1_{m,e} / τ)
    val_f1_per_emo: (M, E) — 모델 m × 감정 e
    출력: (N, E)
    """
    # axis=0 over M
    weights = softmax(val_f1_per_emo / TAU, axis=0)  # (M, E)
    stacked = np.stack(probs_list)                    # (M, N, E)
    weighted = stacked * weights[:, None, :]          # (M, N, E)
    return weighted.sum(axis=0)                        # (N, E)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Device: {DEVICE}, Models: {MODEL_NAMES}, Seeds: {SEEDS}")

    df = load_data()
    print(f"데이터: {len(df)}문장")

    summary_rows = []

    for seed in SEEDS:
        _, val_df, test_df = split(df, seed)
        y_val = np.array(val_df["label_code"])
        y_test = np.array(test_df["label_code"])
        print(f"\n=== seed={seed} | val={len(val_df)} test={len(test_df)} ===")

        val_probs = []
        test_probs = []
        val_f1_macro = []
        val_f1_per_emo = []

        for model_name in MODEL_NAMES:
            print(f"  추론: {model_name}", end="", flush=True)
            vp = softmax_probs(model_name, val_df)
            tp = softmax_probs(model_name, test_df)
            val_probs.append(vp)
            test_probs.append(tp)
            v_pred = vp.argmax(-1)
            f1m = f1_score(y_val, v_pred, average="macro")
            f1e = f1_score(y_val, v_pred, average=None, labels=list(range(6)))
            val_f1_macro.append(f1m)
            val_f1_per_emo.append(f1e)
            print(f" — val F1_macro={f1m:.4f}")

        val_f1_macro = np.array(val_f1_macro)
        val_f1_per_emo = np.array(val_f1_per_emo)  # (M, 6)

        # 기법 A
        probs_A = technique_A_uniform(test_probs)
        pred_A = probs_A.argmax(-1)
        f1_A = f1_score(y_test, pred_A, average="macro")

        # 기법 B
        probs_B = technique_B_model_weighted(test_probs, val_f1_macro)
        pred_B = probs_B.argmax(-1)
        f1_B = f1_score(y_test, pred_B, average="macro")

        # 기법 C
        probs_C = technique_C_per_emotion(test_probs, val_f1_per_emo)
        pred_C = probs_C.argmax(-1)
        f1_C = f1_score(y_test, pred_C, average="macro")

        print(f"  앙상블  A(Uniform)={f1_A:.4f}  B(Model-W)={f1_B:.4f}  C(PerEmo)={f1_C:.4f}")

        # McNemar B vs A, C vs A (binary correct/incorrect)
        def mc(p1, p2):
            t1 = (p1 == y_test).astype(int)
            t2 = (p2 == y_test).astype(int)
            tab = np.zeros((2, 2), dtype=int)
            for a, b in zip(t1, t2):
                tab[a, b] += 1
            r = mcnemar(tab, exact=False, correction=True)
            return float(r.pvalue)

        p_BvsA = mc(pred_B, pred_A)
        p_CvsA = mc(pred_C, pred_A)
        p_CvsB = mc(pred_C, pred_B)

        for tech, f1, pred in [("A_uniform", f1_A, pred_A), ("B_model_w", f1_B, pred_B), ("C_per_emo", f1_C, pred_C)]:
            summary_rows.append({"seed": seed, "technique": tech, "f1_macro": f1, "accuracy": accuracy_score(y_test, pred)})

        # save predictions per seed
        seed_dir = OUTPUT_DIR / f"seed{seed}"
        seed_dir.mkdir(exist_ok=True)
        pd.DataFrame({"true": y_test, "A": pred_A, "B": pred_B, "C": pred_C}).to_csv(seed_dir / "predictions.csv", index=False)
        with (seed_dir / "mcnemar.json").open("w") as f:
            json.dump({"p_BvsA": p_BvsA, "p_CvsA": p_CvsA, "p_CvsB": p_CvsB}, f, indent=2)

    # ── 집계 ──
    sdf = pd.DataFrame(summary_rows)
    agg = sdf.groupby("technique").agg(f1_mean=("f1_macro", "mean"), f1_std=("f1_macro", "std"), acc_mean=("accuracy", "mean"), acc_std=("accuracy", "std")).reset_index()
    agg.to_csv(OUTPUT_DIR / "summary.csv", index=False)
    print("\n=== 종합 (3 seed 평균) ===")
    print(agg.to_string(index=False))

    # 보고서
    md = ["# Q3 앙상블 3종 비교 보고서\n"]
    md.append(f"- 데이터: 6-class 시드 {len(df)}문장")
    md.append(f"- 모델 5 PLM × 3 seeds (val F1로 가중치 도출, test로 평가)\n")
    md.append("## 기법별 결과 (Macro F1)\n")
    md.append("| 기법 | Macro F1 (mean ± std) | Accuracy (mean ± std) |")
    md.append("|---|---|---|")
    for _, row in agg.iterrows():
        md.append(f"| {row['technique']} | {row['f1_mean']:.4f} ± {row['f1_std']:.4f} | {row['acc_mean']:.4f} ± {row['acc_std']:.4f} |")
    best = agg.loc[agg["f1_mean"].idxmax()]
    md.append(f"\n**가장 성능 좋은 기법: `{best['technique']}` (F1={best['f1_mean']:.4f})**\n")
    (OUTPUT_DIR / "summary.md").write_text("\n".join(md), encoding="utf-8")
    print(f"\n보고서: {OUTPUT_DIR / 'summary.md'}")


if __name__ == "__main__":
    main()
