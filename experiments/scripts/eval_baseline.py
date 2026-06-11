"""
eval_baseline.py  —  B_ml-kg-support-agent baseline 재현 평가 스크립트
=======================================================================
emotion-v1의 5 PLM 체크포인트를 B의 시드 데이터(lyrics_sentence_emotion.jsonl)로 재평가.
다중 시드(42, 123, 2024) × 5 PLM = 15회 forward-pass 평가.

실행 전 확인:
  source /home/hj/research/emotion-v1/venv/bin/activate
  cd /home/hj/research/sw_engineering/B_ml-kg-support-agent
  python experiments/scripts/eval_baseline.py 2>&1 | tee experiments/logs/YYYYMMDD_baseline_eval.log

주의: 학습 명령 없음. 순수 평가(forward-pass)만 수행.
"""

import json
import argparse
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, f1_score, classification_report,
    confusion_matrix, matthews_corrcoef,
)
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

# ── 상수 ────────────────────────────────────────────────────────────────────
SEEDS = [42, 123, 2024]
DATA_PATH = Path("/home/hj/research/lyrics_sentence_emotion.jsonl")
MODELS_DIR = Path("/home/hj/research/paper/RQ1/models_singlestage/cond3")  # 실제 학습 가중치 위치 (best_model 하위)
OUTPUT_DIR = Path("/home/hj/research/sw_engineering/B_ml-kg-support-agent/experiments")
LABEL_MAP = {0: "분노", 1: "슬픔", 2: "불안", 3: "상처", 4: "당황", 5: "기쁨"}
# paper RQ1 모델 출력(label_id) → B label_code 매핑
# paper:  0=기쁨, 1=당황, 2=분노, 3=불안, 4=상처, 5=슬픔
# B   :   0=분노, 1=슬픔, 2=불안, 3=상처, 4=당황, 5=기쁨
PAPER_TO_B = {0: 5, 1: 4, 2: 0, 3: 2, 4: 3, 5: 1}
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
MODEL_NAMES = ["klue-bert", "klue-roberta", "kcbert", "koelectra", "deberta-v3"]
BATCH_SIZE = 32
MAX_LEN = 256


# ── 데이터 로드 ──────────────────────────────────────────────────────────────
def load_data(path: Path) -> pd.DataFrame:
    rows = [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    df = pd.DataFrame(rows)
    # 중립(label_code=99) 제거 → 6-class
    df = df[df["label_code"] != 99].reset_index(drop=True)
    return df


def split_data(df: pd.DataFrame, seed: int):
    """70 / 15 / 15 stratified split."""
    train, temp = train_test_split(
        df, test_size=0.30, stratify=df["label_code"], random_state=seed
    )
    val, test = train_test_split(
        temp, test_size=0.50, stratify=temp["label_code"], random_state=seed
    )
    return train.reset_index(drop=True), val.reset_index(drop=True), test.reset_index(drop=True)


# ── 모델 평가 ────────────────────────────────────────────────────────────────
def evaluate_model(model_name: str, test_df: pd.DataFrame) -> dict:
    model_path = MODELS_DIR / model_name / "best_model"
    tokenizer = AutoTokenizer.from_pretrained(str(model_path))
    model = AutoModelForSequenceClassification.from_pretrained(str(model_path)).to(DEVICE)
    model.eval()

    # 텍스트 컬럼 자동 탐지 (sentence / text 둘 다 허용)
    text_col = "sentence" if "sentence" in test_df.columns else "text"
    texts = test_df[text_col].tolist()
    labels = test_df["label_code"].tolist()
    preds = []
    probas = []

    with torch.no_grad():
        for i in range(0, len(texts), BATCH_SIZE):
            batch = tokenizer(
                texts[i : i + BATCH_SIZE],
                padding=True,
                truncation=True,
                max_length=MAX_LEN,
                return_tensors="pt",
            ).to(DEVICE)
            logits = model(**batch).logits
            proba = torch.softmax(logits, dim=-1).cpu().numpy()
            paper_preds = logits.argmax(-1).cpu().tolist()
            preds.extend([PAPER_TO_B[p] for p in paper_preds])
            # probability 텐서도 paper 순서 → B 순서로 재정렬
            reorder = [2, 5, 3, 4, 1, 0]  # B index 0..5에 해당하는 paper index
            proba_reordered = proba[:, reorder]
            probas.extend(proba_reordered.tolist())

    return {
        "accuracy": accuracy_score(labels, preds),
        "f1_macro": f1_score(labels, preds, average="macro"),
        "f1_weighted": f1_score(labels, preds, average="weighted"),
        "mcc": matthews_corrcoef(labels, preds),
        "report": classification_report(
            labels, preds, target_names=list(LABEL_MAP.values()), digits=4
        ),
        "confusion_matrix": confusion_matrix(labels, preds).tolist(),
        "predictions": preds,
        "true_labels": labels,
        "probas": probas,
    }


# ── 감정별 F1 추출 ───────────────────────────────────────────────────────────
def per_emotion_f1(labels, preds) -> dict:
    scores = f1_score(labels, preds, average=None)
    # label_code 순서: 0=분노 1=슬픔 2=불안 3=상처 4=당황 5=기쁨
    return {LABEL_MAP[i]: float(scores[i]) for i in range(len(scores))}


# ── 메인 ────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Baseline 재현 평가 (B 시드 데이터)")
    parser.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    parser.add_argument("--models", nargs="+", default=MODEL_NAMES)
    parser.add_argument("--output_dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "predictions").mkdir(exist_ok=True)

    print(f"Device: {DEVICE}")
    print(f"Seeds: {args.seeds}  |  Models: {args.models}")

    df = load_data(DATA_PATH)
    print(f"데이터 로드: {len(df)}문장 (중립 제거 후)")

    all_rows = []
    emotion_rows = []

    for seed in args.seeds:
        _, _, test_df = split_data(df, seed)
        print(f"\n[seed={seed}] test set: {len(test_df)}문장")

        for model_name in args.models:
            print(f"  평가 중: {model_name} ...", end="", flush=True)
            res = evaluate_model(model_name, test_df)
            print(f"  F1 Macro={res['f1_macro']:.4f}  Acc={res['accuracy']:.4f}")

            # 결과 행 저장
            row = {
                "model": model_name,
                "seed": seed,
                "accuracy": res["accuracy"],
                "f1_macro": res["f1_macro"],
                "f1_weighted": res["f1_weighted"],
                "mcc": res["mcc"],
            }
            all_rows.append(row)

            # 감정별 F1
            pe = per_emotion_f1(res["true_labels"], res["predictions"])
            for emotion, score in pe.items():
                emotion_rows.append({"model": model_name, "seed": seed, "emotion": emotion, "f1": score})

            # 예측 저장 (McNemar 입력용)
            pred_path = args.output_dir / "predictions" / f"{model_name}_seed{seed}.csv"
            pd.DataFrame({"true": res["true_labels"], "pred": res["predictions"]}).to_csv(
                pred_path, index=False
            )

            # Classification report 출력
            print(res["report"])

    # ── 다중 시드 집계 ──────────────────────────────────────────────────────
    raw_df = pd.DataFrame(all_rows)
    agg = (
        raw_df.groupby("model")
        .agg(
            f1_macro_mean=("f1_macro", "mean"),
            f1_macro_std=("f1_macro", "std"),
            accuracy_mean=("accuracy", "mean"),
            accuracy_std=("accuracy", "std"),
            f1_weighted_mean=("f1_weighted", "mean"),
            f1_weighted_std=("f1_weighted", "std"),
            mcc_mean=("mcc", "mean"),
            seed_n=("seed", "count"),
        )
        .reset_index()
    )

    summary_path = args.output_dir / "baseline_results_n3.csv"
    agg.to_csv(summary_path, index=False)
    print(f"\n[저장] {summary_path}")
    print(agg[["model", "f1_macro_mean", "f1_macro_std", "accuracy_mean", "accuracy_std"]].to_string(index=False))

    # 감정별 집계
    emo_df = pd.DataFrame(emotion_rows)
    emo_agg = (
        emo_df.groupby(["model", "emotion"])
        .agg(f1_mean=("f1", "mean"), f1_std=("f1", "std"))
        .reset_index()
    )
    emo_path = args.output_dir / "per_emotion_results_n3.csv"
    emo_agg.to_csv(emo_path, index=False)
    print(f"[저장] {emo_path}")

    # ── AC-1 검증 ──────────────────────────────────────────────────────────
    assert agg["seed_n"].min() >= 3, "AC-1 위반: seed 개수 부족"
    # std가 0인 경우는 seed 간 결과가 완전히 동일한 경우 (경고만)
    zero_std = agg[agg["f1_macro_std"] == 0]["model"].tolist()
    if zero_std:
        print(f"[경고] 다음 모델의 F1 std=0 (시드 간 변동 없음): {zero_std}")
    print("\n[완료] AC-1 통과 (3 seed 평균 ± std 산출)")


if __name__ == "__main__":
    main()
